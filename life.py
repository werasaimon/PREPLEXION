"""Learn a tiny binary convolutional network from pairs of Life frames.

Run with Python 3.10+. No packages or downloads. All boards wrap at the edges.
"""

import argparse
from dataclasses import dataclass
from itertools import product
from random import Random
import sys
from time import perf_counter, sleep

Board = list[list[int]]


def random_board(n: int, rng: Random) -> Board:
    return [[rng.randrange(2) for _ in range(n)] for _ in range(n)]


def teacher(board: Board) -> Board:
    """Reference dynamics, used only for labels and independent comparisons."""
    h, w = len(board), len(board[0])
    counts = [[0] * w for _ in range(h)]
    for y, row in enumerate(board):
        for x, alive in enumerate(row):
            if alive:
                for dy, dx in product((-1, 0, 1), repeat=2):
                    if dy or dx:
                        counts[(y + dy) % h][(x + dx) % w] += 1
    return [[int(n == 3 or (n == 2 and board[y][x]))
             for x, n in enumerate(row)] for y, row in enumerate(counts)]


def patches(board: Board) -> Board:
    """Pack each 3x3 patch into nine bits, top left first."""
    h, w = len(board), len(board[0])
    out = []
    for y in range(h):
        row = []
        for x in range(w):
            bits = 0
            for dy in (-1, 0, 1):
                source = board[(y + dy) % h]
                for dx in (-1, 0, 1):
                    bits = (bits << 1) | source[(x + dx) % w]
            row.append(bits)
        out.append(row)
    return out


def conv(bits: int, mask: int) -> int:
    # One shared filter. A set mask bit has weight 2, all others weight 1.
    return bits.bit_count() + (bits & mask).bit_count()


@dataclass(frozen=True)
class Network:
    mask: int
    low: int
    high: int

    def predict(self, bits: int) -> int:
        z = conv(bits, self.mask)
        # Two differences of ReLUs implement a window on integer inputs.
        a, b = z - self.low, z - self.high
        return max(0, a + 1) - max(0, a) - max(0, b) + max(0, b - 1)

    def step(self, board: Board) -> Board:
        return [[self.predict(x) for x in row] for row in patches(board)]


def fit(samples: dict[int, int]) -> Network | None:
    """Find a unique zero-loss network. Return None for ambiguous examples."""
    pos = [x for x, label in samples.items() if label]
    neg = [x for x, label in samples.items() if not label]
    if not pos:
        return None
    winner = None
    for mask in range(1 << 9):
        scores = [conv(x, mask) for x in pos]
        lo, hi = min(scores), max(scores)
        excluded = {conv(x, mask) for x in neg}
        if any(lo <= z <= hi for z in excluded):
            continue
        # Any wider window still consistent with the data means ambiguity.
        if winner or (lo > 0 and lo - 1 not in excluded) or (
                hi < conv(511, mask) and hi + 1 not in excluded):
            return None
        winner = Network(mask, lo, hi)
    if winner is None:
        raise ValueError("No network in this class fits the frames")
    return winner


def train(seed: int) -> tuple[Network, int, set[int]]:
    rng = Random(seed)
    samples = {}
    for pairs in range(1, 101):
        frame = random_board(6, rng)
        labels = teacher(frame)
        for inputs, targets in zip(patches(frame), labels):
            for x, y in zip(inputs, targets):
                if samples.setdefault(x, y) != y:
                    raise ValueError("Contradictory labels for the same patch")
        model = fit(samples)
        if model is not None:
            return model, pairs, set(samples)
    raise RuntimeError("Could not identify a unique model from 100 frame pairs")


def verify(model: Network, seen: set[int]) -> None:
    for x in range(512):
        bits = f"{x:09b}"
        patch = [[int(c) for c in bits[i:i + 3]] for i in (0, 3, 6)]
        if model.predict(x) != teacher(patch)[1][1]:
            raise AssertionError(f"Ошибка на окрестности {x:09b}")
    print(f"Все 512/512 окрестностей верны, включая {512 - len(seen)} новых.")

    rng = Random(2026)
    for trial in range(10):
        reference = predicted = random_board(32, rng)
        for t in range(1, 21):
            reference = teacher(reference)
            predicted = model.step(predicted)
            if reference != predicted:
                raise AssertionError(f"Расхождение на поле {trial + 1}, шаг {t}")
    print("10 новых полей 32×32, по 20 шагов. Ошибок 0 из 204 800 клеток.")


def play(model: Network, steps: int, seed: int) -> None:
    reference = predicted = random_board(18, Random(seed + 1))
    animate = sys.stdout.isatty()
    mismatches = 0
    if animate:
        print("\033[2J", end="")
    for t in range(steps + 1):
        if animate:
            print("\033[H", end="")
        errors = sum(a != b for row, guess in zip(reference, predicted)
                     for a, b in zip(row, guess))
        mismatches += errors
        print(f"Поколение {t}/{steps}    Расхождений на поле {errors:3d} из 324")
        print(f"{'Эталон B3/S23':^36}    {'Прогноз сети':^36}")
        for left, right in zip(reference, predicted):
            print("    ".join("".join("██" if c else "· " for c in row)
                              for row in (left, right)))
        if t == steps:
            break
        if animate:
            sleep(0.2)
        reference = teacher(reference)
        predicted = model.step(predicted)
    print(f"За {steps} шагов расхождений {mismatches} из {steps * 324}.")


def main() -> None:
    cli = argparse.ArgumentParser(description="Обучение свёрточной сети на CPU")
    cli.add_argument("--seed", type=int, default=1, help="зерно генератора полей")
    cli.add_argument("--play", type=int, default=0, metavar="N",
                     help="показать N поколений рядом с эталоном")
    args = cli.parse_args()
    if args.play < 0:
        cli.error("N должно быть неотрицательным")
    start = perf_counter()
    model, pairs, seen = train(args.seed)
    elapsed = (perf_counter() - start) * 1000
    print(f"Обучение {elapsed:.2f} мс. Пар кадров 6×6 — {pairs}, "
          f"разных окрестностей — {len(seen)}.")
    weights = [1 + int(c) for c in f"{model.mask:09b}"]
    print(f"Фильтр {weights[:3]} {weights[3:6]} {weights[6:]}, "
          f"пороги {model.low} и {model.high}.")
    verify(model, seen)
    if args.play:
        play(model, args.play, args.seed)


if __name__ == "__main__":
    main()
