"""Проверки теорем 1, 2 и 4 из PREPLEXION_oracle.md на точном расчёте."""

from itertools import product
from math import log2
import unittest

from oracle import WORLDS, alive_next, floor, h2, ideal, naive_accuracy, readings, universal


class OracleTests(unittest.TestCase):
    def test_ideal_matches_enumeration_of_hidden_cells(self):
        for hidden, centre, rho, eps in product((0, 4, 8), (0, 1), (0.2, 0.5), (0.0, 0.05)):
            for seen in range(8 - hidden + 1):
                direct = sum(rho**sum(bits) * (1 - rho)**(hidden - sum(bits))
                             * ((1 - eps) if alive_next(centre, seen + sum(bits)) else eps)
                             for bits in product((0, 1), repeat=hidden))
                self.assertAlmostEqual(ideal(centre, seen, hidden, rho, eps), direct)

    def test_full_sensor_reaches_noise_floor_exactly(self):
        for eps in (0.0, 0.01, 0.05, 0.5):
            entropy, accuracy = floor(0, 0.38, eps)
            self.assertAlmostEqual(entropy, h2(eps))
            self.assertAlmostEqual(accuracy, max(eps, 1 - eps))

    def test_hidden_cells_raise_the_floor_but_never_beat_noise(self):
        for rho, eps in WORLDS:
            entropy, accuracy = floor(4, rho, eps)
            self.assertGreaterEqual(entropy, h2(eps) - 1e-12)
            self.assertLessEqual(accuracy, 1 - eps + 1e-12)
            self.assertLessEqual(naive_accuracy(4, rho, eps), accuracy + 1e-12)
        self.assertGreater(floor(4, 0.38, 0.0)[0], 0.5)

    def test_any_other_forecast_loses_more_bits(self):
        hidden, rho, eps = 4, 0.38, 0.05
        best = floor(hidden, rho, eps)[0]
        for shift in (-0.2, -0.01, 0.01, 0.2):
            loss = 0.0
            for centre, seen, weight in readings(hidden, rho):
                q = ideal(centre, seen, hidden, rho, eps)
                guess = min(max(q + shift, 1e-9), 1 - 1e-9)
                loss += weight * (-q * log2(guess) - (1 - q) * log2(1 - guess))
            self.assertGreater(loss, best)

    def test_universal_oracle_regret_is_bounded_on_every_history(self):
        for world in WORLDS:
            for seed in range(3):
                mixture, best = universal(world, 4, 2_000, seed)
                self.assertLessEqual(mixture - best, log2(len(WORLDS)) + 1e-9)


if __name__ == "__main__":
    unittest.main()
