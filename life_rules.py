"""The fixed environment. A move contains only an array of (row, column) pairs."""

import numpy as np

from life import teacher


def transition(field, blocked, flips):
    """Synchronous B3/S23 on a torus, independent flips, then permanent exclusion."""
    raw = np.array(teacher(field.tolist()), dtype=bool)
    return (raw ^ flips) & ~blocked


class Game:
    """The controller gets snapshots, never references to the underlying boards."""

    def __init__(self, start, goal, noise=0.0, seed=0, budget=0):
        if not 0 <= noise <= 1 or budget not in (0, 2, 3):
            raise ValueError("Неверный уровень шума или число меток")
        if (start.shape != goal.shape or start.ndim != 2 or min(start.shape) < 3
                or start.dtype != bool or goal.dtype != bool):
            raise ValueError("Нужны два одинаковых по размеру бинарных поля от 3×3")
        self._field, self._goal = start.copy(), goal.copy()
        self._plain = start.copy()
        self._blocked = np.zeros_like(start)
        self._noise, self._budget = noise, budget
        self._rng = np.random.default_rng(seed)

    def observe(self):
        return self._field.copy(), self._blocked.copy(), self._goal.copy()

    @property
    def plain(self):
        return self._plain.copy()

    @property
    def won(self):
        return np.array_equal(self._field, self._goal)

    def step(self, coordinates):
        if self.won:
            raise RuntimeError("Игра уже остановлена при совпадении с целью")
        coords = np.asarray(coordinates)
        allowed = (self._budget,) if self._budget else (2, 3)
        if (coords.ndim != 2 or coords.shape[1] != 2 or len(coords) not in allowed
                or coords.dtype.kind not in "iu" or (coords < 0).any()
                or (coords >= self._field.shape).any()):
            raise ValueError("Ожидаются две или три допустимые пары координат")
        marks = np.zeros_like(self._field)
        marks[coords[:, 0], coords[:, 1]] = True
        if marks.sum() != len(coords) or np.any(marks & (self._field | self._blocked)):
            raise ValueError("Метки должны быть новыми, различными и на пустых клетках")
        self._blocked |= marks
        flips = self._rng.random(self._field.shape) < self._noise
        self._field = transition(self._field, self._blocked, flips)
        self._plain = transition(self._plain, np.zeros_like(self._blocked), flips)
