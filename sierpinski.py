"""A two-scale Sierpinski target, with the original 8x8 toroidal Life rules."""

import argparse
from math import comb
import os
import sys

if __name__ == "__main__":
    os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np

from control import Controller, animate, describe, run, start_field
from life_rules import transition

# A one-step predecessor selected by solving for the initial field with Z3.
PREPARED = np.array([[cell == "#" for cell in row] for row in (
    ".#.#..#.", ".##.#...", "..#....#", ".#......",
    "#..##...", "##...#..", "#.....#.", ".##.##..")])
row, col = np.indices((8, 8))
GOAL = (col & ~row) == 0  # Pascal's triangle modulo 2, left aligned.
COPIES = (np.s_[:4, :4], np.s_[4:, :4], np.s_[4:, 4:])


def similarity(field):
    """IoU of the entire motif and of its three fixed subtriangles."""
    def iou(part):
        return (field[part] & GOAL[part]).sum() / (field[part] | GOAL[part]).sum()
    return [iou(part) for part in (np.s_[:, :], *COPIES)]


def within_tolerance(fields, goal):
    """Test all four IoUs at once, including for the planner's batch of boards."""
    # IoU >= 2/3 iff 3 * missing + 2 * extra <= target population.
    errors = (fields ^ goal) * (2 + goal)
    passed = errors.sum(axis=(-2, -1)) <= goal.sum()
    for rows, cols in COPIES:
        passed &= errors[..., rows, cols].sum(axis=(-2, -1)) <= goal[rows, cols].sum()
    return passed


def probabilities(blocked, noise):
    """One transition from a noiseless exact solution with the same frozen marks."""
    if (blocked & GOAL).any():
        raise ValueError("В целевых клетках не должно быть запретов")

    def mass(n, cost):
        p = np.zeros(cost * n + 1)
        for i in range(n + 1):
            p[cost * i] = comb(n, i) * noise**i * (1 - noise)**(n - i)
        return p

    # The quadrants are disjoint. Drop masses that fail any local test.
    total = mass(int((~blocked[:4, 4:]).sum()), 2)
    for part in COPIES:
        alive = int(GOAL[part].sum())
        empty = int((~GOAL[part] & ~blocked[part]).sum())
        local = np.convolve(mass(alive, 3), mass(empty, 2))[:alive + 1]
        total = np.convolve(total, local)
    exact = (1 - noise)**int((~blocked).sum())
    return exact, float(total[:GOAL.sum() + 1].sum())


def trials(agent, count, first, noise):
    wins = [0, 0]
    for seed in range(first, first + count):
        initial = start_field(seed, 8)
        frames = run(agent, initial, GOAL, 8, noise, seed + 1_000_000)
        wins[0] += int(any(min(similarity(f.field)) >= 2/3 for f in frames[1:]))
        # Continue the baseline for all eight ticks even if the agent stopped.
        rng = np.random.default_rng(seed + 1_000_000)
        plain = initial
        for _ in range(8):
            plain = transition(plain, np.zeros_like(GOAL), rng.random(GOAL.shape) < noise)
            if min(similarity(plain)) >= 2/3:
                wins[1] += 1
                break
    return wins


def main():
    parser = argparse.ArgumentParser(description="Треугольник Серпинского на поле 8×8")
    parser.add_argument("--noise", type=float, default=0.0, help="Вероятность переворота клетки")
    parser.add_argument("--seed", type=int, help="Случайное поле вместо подобранного старта")
    parser.add_argument("--trials", type=int, help="Число случайных стартов, по 8 тактов")
    parser.add_argument("--exact-search", action="store_true",
                        help="Искать точную копию, применить допуск только к результатам")
    args = parser.parse_args()
    if not 0 <= args.noise <= 1 or (args.seed is not None and args.seed < 0) or (
            args.trials is not None and args.trials < 1):
        parser.error("Проверьте шум, зерно и число стартов")
    agent = Controller()
    agent.learn_games(40)
    if not args.exact_search:
        agent.accept = within_tolerance
    if args.trials:
        controlled, plain = trials(agent, args.trials, args.seed or 0, args.noise)
        print(f"Сходство от 2/3 на обоих масштабах за 8 тактов, шум {args.noise:.2%}")
        print(f"С агентом {controlled}/{args.trials}, без меток {plain}/{args.trials}")
        return

    if args.seed is None:
        print("Специально подобранный старт. Один такт.")
        frames = run(agent, PREPARED, GOAL, 1, args.noise, 1_000_000)
        if not np.array_equal(frames[-1].forecast, GOAL):
            raise RuntimeError("Для найденных меток не выполнено условие точного прогноза")
        exact, approx = probabilities(frames[-1].blocked, args.noise)
        print(f"При шуме {args.noise:.2%} точная копия — {exact:.5%}, сходство от 2/3 — {approx:.5%}.")
    else:
        frames = run(agent, start_field(args.seed, 8), GOAL, 8, args.noise, args.seed + 1_000_000)
        for t, frame in enumerate(frames[1:], 1):
            if min(similarity(frame.field)) >= 2/3:
                frames = frames[:t + 1]
                break
    if sys.stdout.isatty() and os.environ.get("TERM") != "dumb":
        animate(frames, GOAL, 0.9)
    else:
        describe(frames, GOAL)
    results = similarity(frames[-1].field)
    print("Сходство поля и трёх копий — " + ", ".join(f"{s:.1%}" for s in results))
    print("Порог 2/3 пройден." if min(results) >= 2/3 else "Порог 2/3 не пройден.")


if __name__ == "__main__":
    main()
