"""Идеальный и универсальный оракул для одной клетки «Игры жизни» с шумом: точный расчёт.

Мир: случайный суп Bernoulli(rho), один шаг B3/S23, затем каждая клетка переворачивается
с вероятностью eps. Датчик видит клетку i и часть её соседей, остальные соседи скрыты.
Вопрос: жива ли клетка i на следующем шаге. Все вероятности считаются точно, без выборок.
"""

from math import comb, log2
from random import Random


def alive_next(centre: int, neighbours: int) -> bool:
    return neighbours == 3 or (centre == 1 and neighbours == 2)


def h2(p: float) -> float:
    return 0.0 if p in (0.0, 1.0) else -p * log2(p) - (1 - p) * log2(1 - p)


def ideal(centre: int, seen: int, hidden: int, rho: float, eps: float) -> float:
    """Теорема 1: P(Y=1 | показания датчика) — сумма по числу живых скрытых соседей."""
    return sum(comb(hidden, k) * rho**k * (1 - rho)**(hidden - k)
               * ((1 - eps) if alive_next(centre, seen + k) else eps)
               for k in range(hidden + 1))


def readings(hidden: int, rho: float):
    """Все показания датчика (центр, число живых видимых соседей) с их вероятностями."""
    visible = 8 - hidden
    for centre in (0, 1):
        for seen in range(visible + 1):
            yield centre, seen, (rho if centre else 1 - rho) * comb(visible, seen) * rho**seen * (1 - rho)**(visible - seen)


def floor(hidden: int, rho: float, eps: float) -> tuple[float, float]:
    """Наименьшая средняя ошибка в битах H(Y | датчик) и наибольшая доля верных догадок."""
    entropy = accuracy = 0.0
    for centre, seen, weight in readings(hidden, rho):
        q = ideal(centre, seen, hidden, rho, eps)
        entropy += weight * h2(q)
        accuracy += weight * max(q, 1 - q)
    return entropy, accuracy


def naive_accuracy(hidden: int, rho: float, eps: float) -> float:
    """Оракул, который считает скрытых соседей мёртвыми: доля верных догадок."""
    total = 0.0
    for centre, seen, weight in readings(hidden, rho):
        q = ideal(centre, seen, hidden, rho, eps)
        total += weight * (q if alive_next(centre, seen) else 1 - q)
    return total


WORLDS = [(rho, eps) for rho in (0.2, 0.38, 0.6) for eps in (0.0, 0.01, 0.05)]


def universal(true_world, hidden: int, episodes: int, seed: int) -> tuple[float, float]:
    """Теорема 4: смесь по мирам без знания истинного. Возвращает суммарные потери смеси и идеала."""
    rng = Random(seed)
    rho, eps = true_world
    log_weights = [0.0] * len(WORLDS)
    mixture = best = 0.0
    for _ in range(episodes):
        centre = int(rng.random() < rho)
        seen = sum(rng.random() < rho for _ in range(8 - hidden))
        hidden_alive = sum(rng.random() < rho for _ in range(hidden))
        y = int(alive_next(centre, seen + hidden_alive) != (rng.random() < eps))
        top = max(log_weights)
        weights = [2 ** (w - top) for w in log_weights]
        total = sum(weights)
        likelihoods = [ideal(centre, seen, hidden, r, e) if y else 1 - ideal(centre, seen, hidden, r, e)
                       for r, e in WORLDS]
        mixture -= log2(sum(w * p for w, p in zip(weights, likelihoods)) / total)
        best -= log2(ideal(centre, seen, hidden, rho, eps) if y else 1 - ideal(centre, seen, hidden, rho, eps))
        log_weights = [w + log2(p) if p > 0 else float("-inf") for w, p in zip(log_weights, likelihoods)]
    return mixture, best


def main() -> None:
    print("Датчик      rho   eps   дно H, бит  h2(eps)  точность ≤ 1-eps  наивная точность")
    for hidden, name in ((0, "все 8"), (4, "крест")):
        for rho, eps in ((0.38, 0.0), (0.38, 0.01), (0.38, 0.05)):
            entropy, accuracy = floor(hidden, rho, eps)
            print(f"{name:10} {rho:5} {eps:5}   {entropy:9.4f}  {h2(eps):7.4f}  {accuracy:9.4f} ≤ {1 - eps:.2f}"
                  f"   {naive_accuracy(hidden, rho, eps):8.4f}")
    episodes = 10_000
    mixture, best = universal((0.38, 0.05), 4, episodes, 2026)
    print(f"\nУниверсальный оракул: {len(WORLDS)} возможных миров, истинный rho=0.38, eps=0.05, {episodes} эпизодов.")
    print(f"Лишние биты за всю историю {mixture - best:.3f} ≤ log2({len(WORLDS)}) = {log2(len(WORLDS)):.3f}")
    print(f"На один эпизод: смесь {mixture / episodes:.4f}, идеал {best / episodes:.4f}, дно {floor(4, 0.38, 0.05)[0]:.4f}")


if __name__ == "__main__":
    main()
