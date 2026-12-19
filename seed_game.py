"""A finite example of the original PREPLEXION game on Z², without noise."""

from collections import Counter
from itertools import product


WINDOW = set(product(range(-2, 3), repeat=2))
SEED = set(product(range(-3, 4), (-5, 5)))
NEIGHBORS = set(product((-1, 0, 1), repeat=2)) - {(0, 0)}


def step(live):
    """One synchronous B3/S23 step on the infinite, initially empty plane."""
    counts = Counter((x + dx, y + dy) for x, y in live for dx, dy in NEIGHBORS)
    return {c for c, n in counts.items() if n == 3 or (n == 2 and c in live)}


def play(seed, signal):
    grown = step(seed)
    start = (grown - WINDOW) | {(0, signal)}
    middle = step(start)
    return grown, start, middle, step(middle)


def row(live, y):
    cells = "".join("#" if (x, y) in live else "." for x in range(-4, 5))
    edge = "|" if abs(y) <= 2 else " "
    return cells[:2] + edge + cells[2:7] + edge + cells[7:]


def main():
    print("B3/S23 без шума. Между вертикальными чертами — окно задачи 5×5.")
    for signal in (-2, 2):
        frames = play(SEED, signal)
        goal = {(0, -signal)}
        print("\nСигнал " + ("сверху, цель внизу" if signal < 0 else "снизу, цель вверху"))
        print("  ".join(t.center(11) for t in ("Семя", "Рост", "Такт 0", "Такт 1", "Такт 2")))
        for y in range(-8, 9):
            print("  ".join(row(live, y) for live in (SEED, *frames)))
        for name, seed in (("С семенем", SEED), ("Без семени", set())):
            hit = any((live & WINDOW) == goal for live in play(seed, signal)[1:])
            print(name + (" — цель достигнута" if hit else " — цель не достигнута"))


if __name__ == "__main__":
    main()
