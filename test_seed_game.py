"""Check the two original-rule tasks and compare with a padded reference."""

import unittest

from life import teacher
from seed_game import SEED, WINDOW, play


class SeedTests(unittest.TestCase):
    def test_exterior_retains_the_signal(self):
        for s in (-2, 2):
            grown, start, middle, end = play(SEED, s)
            self.assertEqual(len(SEED), 14)
            self.assertEqual(len(grown), 30)
            self.assertEqual(start & WINDOW, {(0, s)})
            self.assertFalse(middle & WINDOW)
            strips = {(x, y) for x in range(-2, 3) for y in (-3, 3)}
            self.assertEqual(middle & strips, {(x, -3 * s // 2) for x in (-1, 0, 1)})
            self.assertEqual(end & WINDOW, {(0, -s)})
            for frame in play(set(), s)[1:]:
                self.assertNotEqual(frame & WINDOW, {(0, -s)})

    def test_independent_dense_replay(self):
        # All three generations remain inside [-8,8]², away from the torus seam.
        axis = range(-10, 11)
        for s in (-2, 2):
            board = [[int((x, y) in SEED) for x in axis] for y in axis]
            board = teacher(board)
            for x, y in WINDOW:
                board[y + 10][x + 10] = int((x, y) == (0, s))
            for expected in play(SEED, s)[1:]:
                live = {(x, y) for x in axis for y in axis if board[y + 10][x + 10]}
                self.assertEqual(live, expected)
                board = teacher(board)
