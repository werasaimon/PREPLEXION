"""Check the multiscale stopping criterion independently of the search."""

import unittest

import numpy as np

from control import Controller, run, start_field
from sierpinski import GOAL, PREPARED, probabilities, similarity, within_tolerance


class TriangleTests(unittest.TestCase):
    def test_missing_copy_fails_despite_global_score(self):
        field = GOAL.copy()
        field[:4, :4] = False
        self.assertEqual(similarity(field)[0], 2/3)
        self.assertFalse(within_tolerance(field, GOAL))

    def test_planner_and_measured_scores_agree(self):
        rng = np.random.default_rng(123)
        fields = GOAL ^ (rng.random((300, 8, 8)) < 0.13)
        expected = [min(similarity(field)) >= 2/3 for field in fields]
        np.testing.assert_array_equal(within_tolerance(fields, GOAL), expected)

    def test_prepared_transition_and_noise(self):
        agent = Controller()
        agent.accept = within_tolerance
        frame = run(agent, PREPARED, GOAL, 1)[-1]
        np.testing.assert_array_equal(frame.field, GOAL)
        self.assertEqual(frame.blocked.sum(), 3)
        self.assertEqual((frame.plain ^ GOAL).sum(), 3)
        self.assertEqual(probabilities(frame.blocked, 0), (1, 1))
        self.assertEqual(probabilities(frame.blocked, 1), (0, 0))
        exact, approx = probabilities(frame.blocked, 0.01)
        self.assertAlmostEqual(exact, 0.99**61)
        self.assertAlmostEqual(approx, 0.9999677453171383)

    def test_first_approximate_hit_stops_the_rollout(self):
        agent = Controller()
        agent.learn_games(40)
        agent.accept = within_tolerance
        frames = run(agent, start_field(0, 8), GOAL, 8)
        self.assertEqual(len(frames) - 1, 7)
        self.assertFalse(any(min(similarity(f.field)) >= 2/3 for f in frames[:-1]))
        self.assertGreaterEqual(min(similarity(frames[-1].field)), 2/3)
        self.assertFalse(np.array_equal(frames[-1].field, GOAL))


if __name__ == "__main__":
    unittest.main()
