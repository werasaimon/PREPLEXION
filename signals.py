"""Binary signals on independently shuffled fields. Only forecasts are scored."""

from fractions import Fraction
from math import comb
from random import Random


def probability(score: int, sign: int) -> float:
    """Posterior predictive probability of Y=1, with a fair prior."""
    t = sign * score
    r = 3.0 ** (-abs(t))
    return 0.25 + 0.5 * (1.0 if t >= 0 else r) / (1.0 + r)


def bayes_risk(m: int) -> Fraction:
    """Exact expectation over the number a of positive signed observations."""
    total = Fraction()
    for a in range(m + 1):
        u, v = 3**a, 3**(m - a)
        mass = Fraction(comb(m, a) * (u + v), 2 * 4**m)
        p = Fraction(1, 4) + Fraction(u, 2 * (u + v))
        total += mass * p * (1 - p)
    return total


def compare(k: int, fields: int, episodes: int, seed: int) -> tuple[float, ...]:
    """Compare four predictions of the same events on fresh fields."""
    if k < 2 or fields < 1 or episodes < 1:
        raise ValueError("Need two families, one training field and one episode")
    rng = Random(seed)
    errors = [0.0] * 4
    for _ in range(episodes):
        theta = [rng.choice((-1, 1)) for _ in range(k)]
        features = [(j, s) for j in range(k) for s in (-1, 1)]

        def new_field():
            rng.shuffle(features)
            return [(j, s, int(rng.random() < 0.5 + s * theta[j] / 4))
                    for j, s in features]

        scores = [0] * k
        # A field contains both signs once per family.
        for _ in range(fields):
            past = new_field()
            for j, sign, y in past:
                scores[j] += sign * (2 * y - 1)
        forecasts = [probability(scores[j], s) for j, s, _ in past]
        test = new_field()
        for pos, (j, sign, y) in enumerate(test):
            # No observation from the current field updates the predictor.
            options = (probability(scores[j], sign), 0.5,
                       probability(scores[(j + 1) % k], sign), forecasts[pos])
            for i, p in enumerate(options):
                errors[i] += (p - y)**2
    return tuple(e / (episodes * 2 * k) for e in errors)


if __name__ == "__main__":
    for m in (0, 1, 3, 6, 15, 31):
        print(f"Примеров на тип {m:2d}    Точный риск {float(bayes_risk(m)):.6f}")
    print("10 000 эпизодов, 8 типов, по 6 наблюдений, зерно 2026")
    for name, error in zip(("Признаки", "Постоянно 0,5", "Чужая память", "По месту"),
                           compare(8, 3, 10_000, 2026)):
        print(f"{name:16} {error:.6f}")
