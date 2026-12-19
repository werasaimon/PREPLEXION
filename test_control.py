"""Regression tests for the fixed laws, learned forecast and controlled rollout."""

from contextlib import redirect_stdout
from io import StringIO
from itertools import combinations
import json
from pathlib import Path
import shutil
import subprocess
import unittest
from unittest.mock import patch

import numpy as np

from control import Controller, animate, pattern, replay, run, start_field, terminal_frame
from exact import max_ticks, optimal_moves
from life import teacher
from life_rules import Game, transition


class GameTests(unittest.TestCase):
    def setUp(self):
        self.empty = np.zeros((6, 6), dtype=bool)
        self.target = pattern("heart", 6)

    def test_invalid_moves_are_rejected_before_any_change(self):
        start = self.empty.copy()
        start[0, 0] = True
        game = Game(start, self.target)
        for move in ([(0, 0), (0, 1)], [(1, 1)], [(2, 2), (2, 2)],
                     [(1, 2)] * 4, [(-1, 2), (3, 4)], [(5, 6), (0, 1)],
                     [(1.5, 1), (1, 0)], self.target):
            with self.subTest(move=move), self.assertRaises(ValueError):
                game.step(move)
        field, blocks, _ = game.observe()
        np.testing.assert_array_equal(field, start)
        self.assertFalse(blocks.any())
        game.step([(1, 2), (3, 4)])
        with self.assertRaises(ValueError):
            game.step([(1, 2), (2, 1)])

    def test_agent_cannot_write_to_world_or_target(self):
        game = Game(self.empty, self.target)
        expected = self.target.copy()
        self.target.fill(False)
        x, blocked, goal = game.observe()
        x.fill(True)
        blocked.fill(True)
        goal.fill(False)
        x, blocked, goal = game.observe()
        self.assertFalse(x.any() or blocked.any() or game.won)
        np.testing.assert_array_equal(goal, expected)

    def test_mark_beats_both_birth_and_noise(self):
        start = self.empty.copy()
        start[1, 1:4] = True
        self.assertTrue(teacher(start.tolist())[2][2])
        game = Game(start, self.target)
        game.step([(2, 2), (4, 5)])
        x, blocked, _ = game.observe()
        self.assertFalse(x[2, 2])
        self.assertTrue(game.plain[2, 2])
        forced = transition(self.empty, blocked, ~self.empty)
        np.testing.assert_array_equal(forced, ~blocked)

    def test_exact_hit_stops_further_updates(self):
        game = Game(self.target, self.target)
        self.assertTrue(game.won)
        with self.assertRaises(RuntimeError):
            game.step([(0, 0), (0, 1)])


@unittest.skipUnless(shutil.which("z3"), "Требуется Z3")
class ExactTests(unittest.TestCase):
    def test_demo_minimum_and_replay(self):
        start, goal = start_field(42, 6), pattern("heart", 6)
        self.assertEqual(max_ticks(goal), 12)
        self.assertEqual(max_ticks(goal, 3), 8)
        self.assertIsNone(optimal_moves(start, goal, ticks=5))
        moves = optimal_moves(start, goal)
        self.assertEqual(len(moves), 6)
        game = Game(start, goal)
        for move in moves:
            self.assertEqual(len(move), 2)
            game.step(move)
        self.assertTrue(game.won)

    def test_unreachable_and_zero_steps(self):
        goal = pattern("heart", 6)
        self.assertEqual(optimal_moves(goal, goal), [])
        self.assertIsNone(optimal_moves(np.zeros_like(goal), goal))
        self.assertIsNone(optimal_moves(pattern("block", 6), goal))

    def test_exhaustive_one_step(self):
        start = start_field(11, 4)
        cells = list(zip(*np.nonzero(~start)))
        best = {}
        for size in (2, 3):
            for move in combinations(cells, size):
                blocked = np.zeros_like(start)
                for point in move:
                    blocked[point] = True
                end = transition(start, blocked, np.zeros_like(start))
                best.setdefault(end.tobytes(), (end, size))
        for end, size in best.values():
            if not np.array_equal(start, end):
                plan = optimal_moves(start, end, ticks=1)
                self.assertEqual(len(plan[0]), size)
        self.assertIsNone(optimal_moves(start, np.ones_like(start), ticks=1))

    def test_timeout_does_not_mean_unreachable(self):
        with patch("exact.subprocess.run", side_effect=subprocess.TimeoutExpired("z3", 1)):
            with self.assertRaises(TimeoutError):
                optimal_moves(start_field(42, 6), pattern("heart", 6))


class ControlTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.agent = Controller()
        cls.wins = cls.agent.learn_games(40)

    def test_vectorized_network_agrees_on_every_neighborhood(self):
        patches = ((np.arange(512)[:, None] >> np.arange(8, -1, -1)) & 1)
        boards = patches.reshape(-1, 3, 3).astype(bool)
        reference = np.array([teacher(x.tolist()) for x in boards], dtype=bool)
        np.testing.assert_array_equal(self.agent.world(boards), reference)

    def test_recorded_success_is_reproducible(self):
        self.assertGreater(self.wins, 0)
        self.assertFalse(np.array_equal(self.agent.params[2], self.agent.base[2]))
        goal = pattern("heart", 6)
        frames = run(self.agent, start_field(42, 6), goal, 10)
        self.assertEqual(len(frames), 7)
        for prev, now in zip(frames, frames[1:]):
            self.assertIn(int(now.marks.sum()), (2, 3))
            self.assertFalse((now.marks & (prev.field | prev.blocked)).any())
            np.testing.assert_array_equal(now.blocked, prev.blocked | now.marks)
            self.assertFalse((now.field & now.blocked).any())
            self.assertFalse(np.array_equal(prev.field, goal))
            np.testing.assert_array_equal(now.forecast, now.field)
        np.testing.assert_array_equal(frames[-1].field, goal)
        self.assertEqual(np.count_nonzero(frames[-1].plain ^ goal), 15)
        html = Path(__file__).with_name("demo.html").read_text(encoding="utf-8")
        data = html.split('id="run">', 1)[1].split("</script>", 1)[0]
        self.assertEqual(json.loads(data), replay(frames, goal, 42, 0))

    def test_noisy_feedback_keeps_all_marks(self):
        goal = pattern("ring", 6)
        frames = run(self.agent, start_field(9, 6), goal, 6, 0.2, 123)
        self.assertGreater(len(frames), 2)
        self.assertTrue(any((f.forecast ^ f.field).any() for f in frames))
        for prev, now in zip(frames, frames[1:]):
            self.assertFalse((now.field & now.blocked).any())
            self.assertFalse((prev.blocked & ~now.blocked).any())

    def test_animation_has_fixed_geometry(self):
        for n in (4, 6, 12):
            goal = pattern("block", n)
            frames = run(self.agent, start_field(19, n), goal, 2, mode="policy")
            for cols in (3 * max(5, n) + 5, 80):
                for t, frame in enumerate(frames):
                    lines = terminal_frame(frame, goal, t, len(frames) - 1, cols, False)
                    self.assertEqual(len(lines), n + 4)
                    self.assertTrue(all(len(line) < cols for line in lines))
                    self.assertNotIn("\033", "".join(lines))

    @patch("control.shutil.get_terminal_size", return_value=(80, 24))
    def test_animation_reuses_rows_and_restores_cursor(self, _size):
        goal = pattern("heart", 6)
        frames = run(self.agent, start_field(42, 6), goal, 6)
        with redirect_stdout(StringIO()) as stream:
            animate(frames, goal, 0)
        output = stream.getvalue()
        self.assertEqual(output.count("\033[10A"), 6)
        self.assertNotIn("\033[2J", output)
        self.assertIn("Цель достигнута", output)
        self.assertTrue(output.endswith("\033[?25h"))
        with patch("control.sleep", side_effect=KeyboardInterrupt), redirect_stdout(StringIO()) as stream:
            with self.assertRaises(KeyboardInterrupt):
                animate(frames, goal, 1)
        self.assertTrue(stream.getvalue().endswith("\033[?25h"))

    def test_no_legal_move_or_impossible_goal(self):
        empty = np.zeros((6, 6), dtype=bool)
        target = pattern("heart", 6)
        frames = run(self.agent, empty, target, 3)
        self.assertTrue(all(not f.field.any() for f in frames))
        self.assertEqual(len(run(self.agent, ~empty, target, 2)), 1)
        self.assertEqual(len(run(self.agent, target, target, 2)), 1)


if __name__ == "__main__":
    unittest.main()
