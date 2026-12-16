"""Finite component diagnostics for the branch reduction and the fixed-scale examples.

Run with Python 3. No graph library or input data is needed. This is not a
simulation of the flow algorithms, their running times, or their precision.
"""
import itertools
from decimal import Decimal as D, getcontext
from random import Random

getcontext().prec = 70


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


def y(z):
    return z / (1 + (1 + z*z).sqrt())


def root(fun, lo, hi):
    assert fun(lo) < 0 < fun(hi)
    for _ in range(210):
        mid = (lo + hi) / 2
        if fun(mid) < 0:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def error(a, b):
    return (a-b)**2 / (a*b)


def start_error(groups, old, new, z, scale):
    total = D(0)
    for count, a, cost in groups:
        a = D(a)
        for f in (1, -1):
            xo = a * (1 + f * y(-a * cost * old)) / scale
            xn = a * (1 + f * y(a * (z - cost * new)))
            total += count * error(xo, xn)
    return total


def test_refinement():
    cases = 0
    for j in range(24, 73, 2):
        size = 2 ** j
        k = 15 * size // 512
        assert size // 4 < 16*(2*k+1) <= size
        for exponent in (6, j // 3, j // 3 + 1):
            t = D(2) ** -exponent
            delta = 4 * t
            r = int(k * delta / 128)
            groups = [(2*k, 1, 1), (1, r, 0)]
            z = root(lambda x: k*y(x/2 - delta) + r*y(r*x), D(0), 2*delta)
            # At the midpoint the private prices are held fixed when T changes.
            trial1 = 1/(1+delta)
            f = 1+y(z/2-delta)
            initial = 2*k*(error(trial1, f)+error(D(1), 2-f))
            initial += start_error(groups[1:], D(0), delta, z, D(1))
            assert initial < size * t*t
            assert z > D("1.96")*delta
            assert 2*k*delta**2/3 > size*t*t/4
            cases += 1
    print(cases, "midpoint refinement tests passed")


def test_exact_start():
    cases = 0
    for j in range(9, 64):
        k = 2**j + 3
        size = 1
        while size < 16*(22*k+1):
            size *= 4
        for exponent in (6, max(6, j // 3), j - 1):
            beta = D(2)**-exponent
            old = D(1)/8
            new = (1+beta)*old
            r = int(k*beta)
            groups = [(9*k, 6, -1), (2*k, 15, 1), (1, r, 0)]
            def surplus(z, multiplier):
                return sum(n*a*y(a*(z/2-cost*multiplier)) for n,a,cost in groups[:2]) + r*y(r*z)
            assert abs(surplus(D(0), old)) < D("1e-40")
            z = root(lambda x: surplus(x, new), -2*new, D(0))
            assert -2*new < z < -beta/65
            e = 2*start_error(groups[:2], old, new, z/2, 1+beta)
            e += start_error(groups[2:], old, new, z, 1+beta)
            assert e <= size * beta**2
            assert 9*k*beta**2/(12*130**2) > D("1e-9")*size*beta**2
            cases += 1
    print(cases, "exact preceding scale tests passed at 70-digit decimal precision")


if __name__ == "__main__":
    path_checks()
    test_refinement()
    test_exact_start()
