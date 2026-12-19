"""Управляемость линейного правила XOR на торе n×n: критерий Калмана над GF(2).

Правило: новая клетка = XOR её самой и четырёх соседей. Игрок на каждом шаге может перевернуть
любые клетки из набора точек управления. Картинку можно получить из любого старта тогда и только
тогда, когда ранг матрицы Калмана [B, AB, A²B, ...] равен числу клеток.
"""

import argparse


def step(state: int, n: int) -> int:
    """A·x: одно применение правила к полю, записанному битами целого числа."""
    result = 0
    for y in range(n):
        for x in range(n):
            bit = 0
            for dy, dx in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0)):
                bit ^= state >> (((y + dy) % n) * n + (x + dx) % n) & 1
            result |= bit << (y * n + x)
    return result


def rank(cells: list[int], n: int) -> int:
    """Размерность множества картинок, достижимых из пустого поля: ранг матрицы Калмана."""
    basis: dict[int, int] = {}
    for cell in cells:
        vector = 1 << cell
        for _ in range(n * n):
            reduced = vector
            while reduced:
                top = reduced.bit_length() - 1
                if top not in basis:
                    basis[top] = reduced
                    break
                reduced ^= basis[top]
            vector = step(vector, n)
    return len(basis)


def greedy(n: int) -> list[int]:
    """Набор точек, дающий полную управляемость; жадный выбор — верхняя оценка их числа."""
    chosen: list[int] = []
    while rank(chosen, n) < n * n:
        chosen.append(max((c for c in range(n * n) if c not in chosen), key=lambda c: rank(chosen + [c], n)))
    return chosen


def main() -> None:
    cli = argparse.ArgumentParser(description="Управляемость правила XOR на торе")
    cli.add_argument("--sizes", type=int, nargs="+", default=[4, 5, 6, 7])
    args = cli.parse_args()
    print("Поле  1 точка  3 точки  точек для полной власти (жадно)")
    for n in args.sizes:
        cells = [0, n + 2, 3 * n + 1]
        print(f"{n}×{n}   {rank(cells[:1], n):3}/{n * n}  {rank(cells, n):3}/{n * n}   {len(greedy(n))}")


if __name__ == "__main__":
    main()
