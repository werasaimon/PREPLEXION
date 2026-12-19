"""Проверки §5 PREPLEXION_oracle.md: симметрия сохраняется, ранг Калмана мал при малом управлении."""

from random import Random
import unittest

from life import teacher
from linear_control import greedy, rank, step


def shift(board, dy, dx):
    n = len(board)
    return [[board[(y - dy) % n][(x - dx) % n] for x in range(n)] for y in range(n)]


class SymmetryTests(unittest.TestCase):
    def test_life_preserves_every_translation_symmetry(self):
        rng = Random(5)
        for period in (1, 2, 3):
            tile = [[rng.random() < 0.4 for _ in range(period)] for _ in range(period)]
            board = [[tile[y % period][x % period] for x in range(6)] for y in range(6)]
            for _ in range(20):
                board = teacher(board)
                self.assertEqual(shift(board, period, 0), board)
                self.assertEqual(shift(board, 0, period), board)

    def test_xor_rule_commutes_with_shift(self):
        n, rng = 5, Random(1)
        for _ in range(20):
            state = rng.getrandbits(n * n)
            moved = sum(((state >> (y * n + x)) & 1) << (y * n + (x + 1) % n) for y in range(n) for x in range(n))
            moved_after = sum(((step(state, n) >> (y * n + x)) & 1) << (y * n + (x + 1) % n)
                              for y in range(n) for x in range(n))
            self.assertEqual(step(moved, n), moved_after)


class ControlTests(unittest.TestCase):
    def test_few_control_points_reach_only_a_small_part(self):
        self.assertEqual(rank([0], 5), 4)
        self.assertEqual(rank([0, 7, 16], 5), 12)

    def test_greedy_set_gives_full_control(self):
        for n in (4, 5):
            cells = greedy(n)
            self.assertEqual(rank(cells, n), n * n)
            self.assertLess(len(cells), n * n)


if __name__ == "__main__":
    unittest.main()
