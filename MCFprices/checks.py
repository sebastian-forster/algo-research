"""Compare the contraction of a signed path with enumeration on small instances."""
import itertools
from random import Random


def path_checks():
    """Compare signed path contraction against all feasible integral choices."""
    rng = Random(20261215)
    for _ in range(500):
        n = rng.randrange(2, 7)
        capacity = [rng.randrange(1, 4) for _ in range(n)]
        sign = [rng.choice((-1, 1)) for _ in range(n)]
        cost = [rng.randrange(-5, 6) for _ in range(n)]
        demand = [rng.randrange(-2, 3) for _ in range(n - 1)]
        offset = [0]
        for x in demand:
            offset.append(offset[-1] - x)
        intervals = [sorted((-v, s * c - v)) for v, c, s in zip(offset, capacity, sign)]
        left, right = max(i[0] for i in intervals), min(i[1] for i in intervals)
        slope = sum(s * c for s, c in zip(sign, cost))
        fixed = sum(s * c * v for s, c, v in zip(sign, cost, offset))
        contracted = {(x, x + offset[-1], fixed + slope * x)
                      for x in range(left, right + 1)}
        actual = set()
        for f in itertools.product(*(range(c + 1) for c in capacity)):
            y = [s * a for s, a in zip(sign, f)]
            if [x - z for x, z in zip(y, y[1:])] == demand:
                actual.add((y[0], y[-1], sum(c * a for c, a in zip(cost, f))))
        assert actual == contracted
    print("500 exact path comparisons passed")


if __name__ == "__main__":
    path_checks()
