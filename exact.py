"""Bounded exact planning for the deterministic game. Requires the Z3 executable."""

import re
import subprocess
from time import monotonic

import numpy as np

from life_rules import Game


def max_ticks(goal, budget=0):
    """No permanent mark on a goal cell can occur in a winning plan."""
    return int((~goal).sum()) // (budget or 2)


def _encode(start, goal, ticks, budget, cap):
    """Boolean variables for occupied cells x, accumulated bans b and actions a."""
    h, w = start.shape
    cells = range(start.size)
    lines = ["(set-logic ALL)"]

    def require(expr):
        lines.append(f"(assert {expr})")

    def count(kind, n, names):
        return f"((_ at-{kind} {n}) {' '.join(names)})"

    for t in range(ticks + 1):
        for i in cells:
            for family in ("xba" if t < ticks else "xb"):
                lines.append(f"(declare-const {family}{t}_{i} Bool)")
    for i in cells:
        require(f"(= x0_{i} {str(bool(start.flat[i])).lower()})")
        require(f"(not b0_{i})")
        require(f"(= x{ticks}_{i} {str(bool(goal.flat[i])).lower()})")

    all_actions = []
    for t in range(ticks):
        actions = [f"a{t}_{i}" for i in cells]
        all_actions.extend(actions)
        require(count("least", budget or 2, actions))
        require(count("most", budget or 3, actions))
        for i in cells:
            r, c = divmod(i, w)
            neighbors = [f"x{t}_{((r + dy) % h) * w + (c + dx) % w}"
                         for dy in (-1, 0, 1) for dx in (-1, 0, 1) if dx or dy]
            a, x, b = actions[i], f"x{t}_{i}", f"b{t}_{i}"
            next_b = f"b{t + 1}_{i}"
            require(f"(=> {a} (not (or {b} {x})))")
            require(f"(= {next_b} (or {b} {a}))")
            if goal.flat[i]:
                require(f"(not {a})")
            # B3/S23 iff n <= 3 and n + current_bit >= 3.
            upper = count("most", 3, neighbors)
            lower = count("least", 3, neighbors + [x])
            require(f"(= x{t + 1}_{i} (and (not {next_b}) {upper} {lower}))")
    if cap < 3 * ticks:
        require(count("most", cap, all_actions))
    lines.append("(check-sat-using (then simplify propagate-values solve-eqs card2bv bit-blast sat))")
    return "\n".join(lines)


def _solve(start, goal, ticks, budget, cap, deadline):
    program = _encode(start, goal, ticks, budget, cap)
    try:
        process = subprocess.run(
            ["z3", "-in", "-smt2", "-model"], input=program, text=True,
            capture_output=True, timeout=max(0, deadline - monotonic()))
    except subprocess.TimeoutExpired:
        raise TimeoutError(f"Такт {ticks}. Истекло время поиска, результат неизвестен.") from None
    except FileNotFoundError:
        raise RuntimeError("Для точного режима нужна программа z3 в PATH.") from None
    output = process.stdout.strip()
    if process.returncode or not (output == "unsat" or output.startswith("sat\n")):
        raise RuntimeError(f"Z3 не дал ответа на такте {ticks}. {(output or process.stderr)[:200]}")
    if output == "unsat":
        return None
    moves = [[] for _ in range(ticks)]
    for t, i in re.findall(r"\(define-fun a(\d+)_(\d+)\s+\(\)\s+Bool\s+true\s*\)", output):
        moves[int(t)].append(divmod(int(i), start.shape[1]))

    # Replay the witness with the unmodified game, independently of the SMT encoding.
    game = Game(start, goal, budget=budget)
    for move in moves:
        game.step(sorted(move))
    if not game.won or sum(map(len, moves)) > cap:
        raise RuntimeError("Проверка решения в Game не прошла.")
    return moves


def optimal_moves(start, goal, ticks=None, budget=0, timeout=60):
    """Minimize first hitting time, then mark count. None means UNSAT within the limit."""
    game = Game(start, goal, budget=budget)
    if game.won:
        return []
    limit = max_ticks(goal, budget)
    if ticks is not None:
        limit = min(ticks, limit)
    deadline = monotonic() + timeout
    for t in range(1, limit + 1):
        # Try each exact length: a transient goal need not persist for another tick.
        candidate = _solve(start, goal, t, budget, (budget or 3)*t, deadline)
        if candidate is None:
            continue
        low, high = (budget or 2)*t, sum(map(len, candidate))
        while low < high:
            cap = (low + high) // 2
            shorter = _solve(start, goal, t, budget, cap, deadline)
            if shorter is None:
                low = cap + 1
            else:
                candidate, high = shorter, sum(map(len, shorter))
        return candidate
    return None
