"""Goal-conditioned control of Conway's Life by blocking 2 or 3 births per tick."""

import argparse
from dataclasses import dataclass
from itertools import combinations
import json
import math
import os
from pathlib import Path
import shutil
import sys
from time import sleep

if __name__ == "__main__":
    os.environ["OPENBLAS_NUM_THREADS"] = "1"

import numpy as np

from life import train
from life_rules import Game, transition


PATTERNS = {
    "block": ("##", "##"),
    "ring": (".#.", "#.#", ".#."),
    "glider": (".#.", "..#", "###"),
    "cross": (".#.", "###", ".#."),
    "heart": (".#.#.", "#####", ".###.", "..#.."),
}


def pattern(name, size):
    rows = PATTERNS.get(name)
    if rows is None:
        rows = Path(name).read_text(encoding="utf-8").strip().splitlines()
    if not rows or len(rows) > size or not 1 <= len(rows[0]) <= size or any(
            len(r) != len(rows[0]) or set(r) - set("#.01") for r in rows):
        raise ValueError(f"Нужен прямоугольник до {size}×{size} из . и # либо 0 и 1")
    field = np.zeros((size, size), dtype=bool)
    y, x = (size - len(rows)) // 2, (size - len(rows[0])) // 2
    field[y:y + len(rows), x:x + len(rows[0])] = [
        [c in "#1" for c in row] for row in rows]
    return field


class Predictor:
    """Vectorized application of the learned network from life.py, no teacher calls."""

    def __init__(self):
        model, _, _ = train(1)
        self.table = np.array([model.predict(p) for p in range(512)], dtype=bool)

    def __call__(self, x):
        row = 4 * np.roll(x, 1, -1).astype(np.uint16) + 2 * x.astype(np.uint16)
        row += np.roll(x, -1, -1)
        code = 64 * np.roll(row, 1, -2) + 8 * row + np.roll(row, -1, -2)
        return self.table[code]


def around(a):
    a = a.astype(np.float32)
    row = np.roll(a, 1, -1) + a + np.roll(a, -1, -1)
    return (np.roll(row, 1, -2) + row + np.roll(row, -1, -2) - a) / 4


def features(x, blocked, goal, y, z):
    """Shared channels at each cell. y,z are two forecasts without extra marks."""
    goal = np.broadcast_to(goal, x.shape)
    channels = (x, blocked, goal, y, z, around(x), around(blocked), around(goal),
                around(y), around(z), around(y & goal), around(z & goal))
    return np.stack(channels, axis=-1).astype(np.float32)


def loss(x, goal):
    # Missing a target pixel is costlier than keeping a stray one.
    return ((x ^ goal) * (1 + 2 * goal)).sum(axis=(-2, -1))


def learn_policy(world, seed=731):
    """Fit per-pixel action scores from counterfactual two-step rollouts."""
    rng = np.random.default_rng(seed)
    x = rng.random((384, 6, 6)) < 0.37
    blocked = (rng.random(x.shape) < 0.12) & ~x
    goal = (rng.random(x.shape) < 0.2) & ~blocked
    y = world(x) & ~blocked
    z = world(y) & ~blocked
    b, i, j = np.nonzero(~(x | blocked | goal))
    inputs = features(x, blocked, goal, y, z)[b, i, j]
    # Measure the effect of forbidding each legal cell, using the learned world.
    changed = y[b].copy()
    changed[np.arange(len(b)), i, j] = False
    after = world(changed) & ~blocked[b]
    after[np.arange(len(b)), i, j] = False
    labels = (loss(y, goal)[b] - loss(changed, goal[b]) +
              0.8 * (loss(z, goal)[b] - loss(after, goal[b])))
    labels = labels.astype(np.float32)[:, None]

    # Two shared 1x1 layers, trained with mini-batch gradient descent and Adam.
    w = rng.normal(0, 0.3, (inputs.shape[1], 24)).astype(np.float32)
    bias = np.zeros(24, dtype=np.float32)
    v = np.zeros((24, 1), dtype=np.float32)
    params = (w, bias, v)
    first = [np.zeros_like(p) for p in params]
    second = [np.zeros_like(p) for p in params]
    for t in range(1, 401):
        batch = rng.integers(len(b), size=192)
        a = inputs[batch]
        h = np.tanh(a @ w + bias)
        err = (h @ v - labels[batch]) / len(batch)
        back = (err @ v.T) * (1 - h*h)
        for p, grad, m, s in zip(params, (a.T @ back, back.sum(0), h.T @ err),
                                 first, second):
            m[:] = 0.9 * m + 0.1 * grad
            s[:] = 0.999 * s + 0.001 * grad**2
            p -= 0.015 * (m / (1 - 0.9**t)) / (np.sqrt(s / (1 - 0.999**t)) + 1e-8)
    return params


def hidden(params, x, blocked, goal, y, z):
    w, bias, _ = params
    return np.tanh(features(x, blocked, goal, y, z) @ w + bias)


def scores(params, x, blocked, goal, y, z):
    h = hidden(params, x, blocked, goal, y, z)
    return np.where(x | blocked | goal, -np.inf, (h @ params[2])[..., 0])


def combinations_of_marks(k, budget):
    # Double the last index for pairs, so both sizes fit one scatter operation.
    groups = [c if len(c) == 3 else c + (c[-1],)
              for n in ((budget,) if budget else (2, 3))
              for c in combinations(range(k), n)]
    return np.asarray(groups)


class Controller:
    def __init__(self, width=96, budget=0):
        self.world = Predictor()
        self.base = learn_policy(self.world)
        self.params = self.base
        self.width = width
        self.budget = budget
        self.groups = combinations_of_marks(7, budget)
        # Optional goal test for batches of predicted boards and single observations.
        self.accept = None

    def learn_games(self, games):
        """Adjust the action head by ranking played marks above alternatives.

        Episodes use a separate random stream and finish before the test starts.
        The learner keeps weights, not the list of moves from any episode.
        """
        rng = np.random.default_rng(77071)
        comparisons = []
        wins = 0
        for i in range(games):
            target = pattern(tuple(PATTERNS)[i % len(PATTERNS)], 6)
            start = rng.random((6, 6)) < 0.38
            frames = run(self, start, target, 6)
            if not np.array_equal(frames[-1].field, target):
                continue
            wins += 1
            for frame, following in zip(frames, frames[1:]):
                x, mask = frame.field, frame.blocked
                y = self.world(x) & ~mask
                z = self.world(y) & ~mask
                h = hidden(self.params, x, mask, target, y, z)
                chosen = h[following.marks]
                others = h[~(x | mask | target | following.marks)]
                if len(others):
                    comparisons.append((chosen[:, None] - others).reshape(-1, h.shape[-1]))
        if comparisons:
            # Ridge regression on pairs, anchored at the original output weights.
            d = np.concatenate(comparisons).astype(np.float64)
            w, bias, v = self.params
            reg = np.eye(d.shape[1]) * (0.05 * len(d))
            updated = np.linalg.solve(d.T @ d + reg, d.sum(axis=0)[:, None] + reg @ v)
            self.params = (w, bias, updated.astype(np.float32))
        return wins

    def proposals(self, x, masks, goal, params):
        y = self.world(x) & ~masks
        z = self.world(y) & ~masks
        values = scores(params, x, masks, goal, y, z).reshape(len(x), -1)
        ranked = np.argsort(-values, axis=1, kind="stable")[:, :7]
        choices = ranked[:, self.groups]
        ok = np.isfinite(values[np.arange(len(x))[:, None], choices[:, :, -1]])
        parents, groups = np.nonzero(ok)
        cells = choices[parents, groups]
        marks = np.zeros((len(cells), values.shape[1]), bool)
        marks[np.arange(len(cells))[:, None], cells] = True
        marks = marks.reshape((-1,) + goal.shape)
        return parents, y[parents] & ~marks, masks[parents] | marks, marks

    def plan(self, field, blocked, goal, horizon):
        best, error = [], np.inf
        for params in (self.params, self.base):
            moves, cost = self.search(field, blocked, goal, horizon, params)
            if cost < error:
                best, error = moves, cost
            if error == 0 or self.params is self.base:
                break
        return best

    def search(self, field, blocked, goal, horizon, params):
        """Propose a sequence up to a predicted hit. Never reads future noise."""
        x, masks = field[None], blocked[None]
        paths = [[]]
        for depth in range(horizon):
            parents, states, new_masks, marks = self.proposals(x, masks, goal, params)
            if not len(parents):
                break
            current = loss(states, goal)
            best = int(current.argmin())
            if self.accept is not None:
                accepted = self.accept(states, goal)
                if accepted.any():
                    best = int(np.where(accepted, current, np.inf).argmin())
                    return paths[parents[best]] + [marks[best].copy()], 0
            if current[best] == 0 or depth + 1 == horizon:
                return paths[parents[best]] + [marks[best].copy()], current[best]
            future = self.world(states) & ~new_masks
            rank = current + 0.75 * loss(future, goal)
            # Keep distinct fields first; unused marks can otherwise fill the beam.
            order = np.argsort(rank, kind="stable")
            packed = np.packbits(states.reshape(len(states), -1), axis=1)
            unique, reserve, seen = [], [], set()
            for idx in order:
                key = packed[idx].tobytes()
                if key in seen:
                    reserve.append(idx)
                else:
                    seen.add(key)
                    unique.append(idx)
                if len(unique) == self.width:
                    break
            keep = (unique + reserve)[:self.width]
            x, masks = states[keep], new_masks[keep]
            paths = [paths[parents[i]] + [marks[i].copy()] for i in keep]
        best = int(loss(x, goal).argmin())
        return paths[best], loss(x[best], goal)


@dataclass
class Frame:
    field: np.ndarray
    blocked: np.ndarray
    marks: np.ndarray
    plain: np.ndarray
    forecast: np.ndarray


def run(agent, start, goal, ticks, noise=0, seed=0, mode="plan"):
    game = Game(start, goal, noise, seed, agent.budget)
    field, blocked, goal = game.observe()
    frames = [Frame(field, blocked, blocked, game.plain, field)]
    plan = []
    for tick in range(ticks):
        if game.won or (tick and agent.accept is not None and agent.accept(field, goal)):
            break
        if mode == "policy":
            y = agent.world(field) & ~blocked
            z = agent.world(y) & ~blocked
            value = scores(agent.params, field, blocked, goal, y, z).ravel()
            indexes = np.argsort(-value, kind="stable")
            count = agent.budget or (3 if value[indexes[2]] > 0 else 2)
            if not np.isfinite(value[indexes[count - 1]]):
                break
            marks = np.zeros_like(field)
            marks.flat[indexes[:count]] = True
        else:
            if not plan:
                plan = agent.plan(field, blocked, goal, ticks - tick)
            if not plan:
                break
            marks = plan.pop(0)
        forecast = agent.world(field) & ~(blocked | marks)
        game.step(np.argwhere(marks))
        field, blocked, goal = game.observe()
        if not np.array_equal(field, forecast):
            plan = []
        frames.append(Frame(field, blocked, marks, game.plain, forecast))
    return frames


def start_field(seed, size):
    return np.random.default_rng(seed).random((size, size)) < 0.38


def exact_run(start, goal, args):
    from exact import max_ticks, optimal_moves

    budget = args.marks or 0
    bound = max_ticks(goal, budget)
    horizon = min(bound, args.ticks) if args.ticks is not None else bound
    moves = optimal_moves(start, goal, horizon, budget, args.timeout)
    if moves is None:
        if horizon == bound:
            print(f"Цель недостижима. Проверены все возможные сроки до {bound} тактов.")
        else:
            print(f"За {horizon} тактов решения нет. Общая граница — {bound}.")
        return None
    print(f"Точный оптимум. Тактов — {len(moves)}, меток — {sum(map(len, moves))}.")
    game = Game(start, goal, budget=budget)
    x, blocked, _ = game.observe()
    frames = [Frame(x, blocked, blocked, game.plain, x)]
    for move in moves:
        previous = blocked
        game.step(move)
        x, blocked, _ = game.observe()
        frames.append(Frame(x, blocked, blocked ^ previous, game.plain, x))
    return frames


def exact_trials(goal, args):
    from exact import optimal_moves

    solved = []
    unknown = []
    for seed in range(args.seed, args.seed + args.trials):
        try:
            moves = optimal_moves(start_field(seed, args.size), goal, args.ticks,
                                  args.marks or 0, args.timeout)
        except TimeoutError:
            unknown.append(seed)
            continue
        if moves is not None:
            solved.append(seed)
    print(f"Достижимо в пределах проверки — {len(solved)}/{args.trials}. Зёрна {solved}")
    print(f"Доказано отсутствие решения в этих пределах — {args.trials-len(solved)-len(unknown)}.")
    print(f"Поиск не завершён — {len(unknown)}. Зёрна {unknown}")


def describe(frames, goal):
    for t, frame in enumerate(frames):
        print(f"Такт {t}    новых меток {frame.marks.sum()}    "
              f"отличий от цели {(frame.field ^ goal).sum()}    "
              f"без управления {(frame.plain ^ goal).sum()}")
        print("Без меток С агентом Цель" if len(goal) == 6 else
              "    ".join(s.ljust(len(goal)) for s in ("Мир", "Агент", "Цель")))
        cells = np.where(frame.field, "#", np.where(frame.marks, "+",
                         np.where(frame.blocked, "x", ".")))
        for row in zip(np.where(frame.plain, "#", "."), cells, np.where(goal, "#", ".")):
            print("    ".join("".join(r) for r in row))
    print("Цель достигнута. Игра остановлена." if np.array_equal(frames[-1].field, goal)
          else "Точного совпадения за доступные ходы нет.")


def terminal_frame(frame, goal, tick, last, columns, color):
    """Render a fixed-height panel. Reserve the last column to avoid autowrap."""
    n = len(goal)
    wide = columns > 3 * max(12, 2 * n) + 6
    width = max(12, 2 * n) if wide else max(5, n)
    gap = "   " if wide else "  "
    pad = (width - n * (2 if wide else 1)) // 2

    def paint(text, code):
        return f"\033[{code}m{text}\033[0m" if color else text

    live = paint("██" if wide else "█", "1;36")
    empty = paint("· " if wide else "·", "2")
    new = paint("+ " if wide else "+", "1;33")
    old = paint("x " if wide else "x", "33")
    step = f"Такт {tick}/{last}"
    marks = f"Новых меток {frame.marks.sum()}    Всего {frame.blocked.sum():2d}"
    labels = ("Без меток", "С агентом", "Цель") if wide else ("Мир", "Агент", "Цель")
    lines = [step + "    " + marks if wide else step,
             gap.join(label.center(width) for label in labels)]
    for y in range(n):
        rows = []
        for board in (frame.plain, frame.field, goal):
            row = []
            for x in range(n):
                symbol = live if board[y, x] else empty
                if board is frame.field and frame.blocked[y, x]:
                    symbol = new if frame.marks[y, x] else old
                row.append(symbol)
            rows.append(" " * pad + "".join(row) + " " * (width - pad - n * (2 if wide else 1)))
        lines.append(gap.join(rows))
    prefix = "Отличий " if wide else "Δ"
    lines.append(gap.join(f"{prefix}{(board ^ goal).sum():3d}".center(width)
                          for board in (frame.plain, frame.field)))
    if tick == last:
        won = np.array_equal(frame.field, goal)
        lines.append(paint("Цель достигнута" if won else "Нет точной копии", "1;32" if won else "1;33"))
    else:
        lines.append("██ живая   + новая метка   x запрет" if wide else "+ новая  x запрет")
    return lines


def animate(frames, goal, delay):
    """Refresh only the board area, leaving scrollback and the last frame intact."""
    color = "NO_COLOR" not in os.environ
    height = 0
    try:
        for t, frame in enumerate(frames):
            cols, rows = shutil.get_terminal_size()
            if cols <= 3 * max(5, len(goal)) + 4 or rows < len(goal) + 5:
                print("Увеличьте окно терминала или задайте --no-animate.")
                return
            lines = terminal_frame(frame, goal, t, len(frames) - 1, cols, color)
            move = f"\033[{height}A\r" if height else "\033[?25l"
            # One write per generation, with no screen clearing between frames.
            sys.stdout.write(move + "".join(line + "\033[K\r\n" for line in lines))
            sys.stdout.flush()
            height = len(lines)
            if t < len(frames) - 1:
                sleep(delay)
    finally:
        sys.stdout.write("\033[?25h")
        sys.stdout.flush()


def replay(frames, goal, seed, noise):
    def bits(grid):
        return "".join("1" if x else "0" for x in grid.flat)
    return dict(seed=seed, noise=noise, size=len(goal), goal=bits(goal),
                frames=[{k: bits(v) for k, v in vars(frame).items()} for frame in frames])


def write_html(path, data):
    template = Path(__file__).with_name("demo.html")
    if path.resolve() == template.resolve():
        raise ValueError("Укажите новое имя файла для просмотра")
    html = template.read_text(encoding="utf-8")
    prefix = '<script type="application/json" id="run">'
    start = html.index(prefix) + len(prefix)
    with path.open("x", encoding="utf-8") as output:
        output.write(html[:start] + json.dumps(data) + html[html.index("</script>", start):])


def benchmark(agent, goal, args):
    totals = dict.fromkeys(("Без меток", "Только сеть", "Сеть и поиск"), 0)
    for i in range(args.trials):
        seed = args.seed + i
        start = start_field(seed, args.size)
        rng = np.random.default_rng(seed + 1_000_000)
        natural = start.copy()
        for _ in range(args.ticks):
            if np.array_equal(natural, goal):
                break
            natural = transition(natural, np.zeros_like(goal), rng.random(goal.shape) < args.noise)
        totals["Без меток"] += int(np.array_equal(natural, goal))
        for label, mode in (("Только сеть", "policy"), ("Сеть и поиск", "plan")):
            frames = run(agent, start, goal, args.ticks, args.noise, seed + 1_000_000, mode)
            totals[label] += int(np.array_equal(frames[-1].field, goal))
    for label, count in totals.items():
        print(f"{label}  {count}/{args.trials}")


def main():
    cli = argparse.ArgumentParser(description="Управление игрой «Жизнь» через запреты")
    cli.add_argument("--target", default="heart", help="Имя фигуры или путь к сетке из # и .")
    cli.add_argument("--size", type=int, default=6, choices=range(4, 13))
    cli.add_argument("--seed", type=int, default=42)
    cli.add_argument("--start", help="Имя фигуры или файл стартового поля вместо случайного")
    cli.add_argument("--ticks", type=int, help="Максимум тактов (6, для exact — до исчерпания меток)")
    cli.add_argument("--timeout", type=float, default=60, help="Лимит секунд на точный поиск")
    cli.add_argument("--noise", type=float, default=0, help="Вероятность переворота бита")
    cli.add_argument("--marks", type=int, choices=(2, 3), help="Фиксировать число меток")
    cli.add_argument("--games", type=int, default=40, help="Учебные партии перед стартом")
    cli.add_argument("--width", type=int, default=96, help="Число сохраняемых вариантов")
    cli.add_argument("--mode", choices=("plan", "policy", "exact"), default="plan")
    cli.add_argument("--delay", type=float, default=0.8, metavar="SEC",
                     help="Пауза между тактами в секундах (по умолчанию 0.8)")
    cli.add_argument("--no-animate", action="store_true", help="Вывести текстовый журнал")
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--trials", type=int, help="Сравнить способы на N новых полях")
    group.add_argument("--html", type=Path, help="Сохранить повтор в новый HTML-файл")
    args = cli.parse_args()
    if args.mode == "exact" and args.noise:
        cli.error("Точный режим рассчитан на игру без шума.")
    if args.start and args.trials is not None:
        cli.error("Для серии случайных полей не указывайте --start.")
    if args.mode != "exact" and args.ticks is None:
        args.ticks = 6
    if not math.isfinite(args.timeout) or args.timeout <= 0:
        cli.error("Лимит времени должен быть конечным положительным числом.")
    if not math.isfinite(args.delay) or args.delay < 0:
        cli.error("Пауза должна быть конечным неотрицательным числом")
    if (not 0 <= args.noise <= 1 or not 1 <= args.width <= 512 or args.games < 0
            or args.seed < 0 or (args.ticks is not None and args.ticks < 1)
            or (args.trials is not None and args.trials < 1)):
        cli.error("Проверьте шум, число тактов, размер поиска и параметры опытов")
    try:
        goal = pattern(args.target, args.size)
        start = pattern(args.start, args.size) if args.start else start_field(args.seed, args.size)
        if args.mode == "exact":
            if args.trials:
                exact_trials(goal, args)
                return
            frames = exact_run(start, goal, args)
            if frames is None:
                return
        else:
            agent = Controller(args.width, args.marks or 0)
            wins = agent.learn_games(args.games)
            print(f"Прошлых партий {args.games}, точных решений для обучения {wins}.")
            if args.trials:
                benchmark(agent, goal, args)
                return
            frames = run(agent, start, goal, args.ticks, args.noise, args.seed + 1_000_000, args.mode)
        if args.html:
            write_html(args.html, replay(frames, goal, args.seed, args.noise))
        if sys.stdout.isatty() and os.environ.get("TERM") != "dumb" and not args.no_animate:
            animate(frames, goal, args.delay)
        else:
            describe(frames, goal)
    except KeyboardInterrupt:
        raise SystemExit(130)
    except (ValueError, OSError, RuntimeError) as exc:
        cli.error(str(exc))


if __name__ == "__main__":
    main()
