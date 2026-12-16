"""Small diagnostic for projected price adjustment, using exhaustive cut queries.

Run python3 checks_projected.py. The experiment uses floats for the search, exact
fractions for the grid and rounding, and brute force to check each optimum.
It does not implement a dynamic data structure or prove a precision bound.
"""
from fractions import Fraction as F
from itertools import product, permutations
from math import ceil, floor, log2, sqrt
from random import Random


def net(n, arcs, x):
    inflow = [0] * n
    for (i, j, _, _), a in zip(arcs, x):
        inflow[i] -= a
        inflow[j] += a
    return inflow


def optimum(n, arcs, d):
    costs = (sum(a * e[3] for a, e in zip(x, arcs))
             for x in product(*(range(e[2] + 1) for e in arcs))
             if net(n, arcs, x) == d)
    return min(costs, default=None)


def price_response(arcs, P, T, delta):
    x, w, p = [], [], []
    for i, j, u, c in arcs:
        r = T * c - P[j] + P[i]
        U = u + 2 * delta
        a = U * abs(r)
        width = 2 * U / (2 + a + sqrt(4 + a * a))
        x.append(width - delta if r >= 0 else u + delta - width)
        w.append(width)
        p.append(r)
    return x, w, p


def tree_repair(n, arcs, d, x, w):
    # Kruskal, then a leaf-to-root sweep.
    bits = max(0, ceil(log2(16 * len(arcs) / min(w))))
    g = [F(floor(amt * (1 << bits)), 1 << bits) for amt in x]
    parent = list(range(n))
    def root(a):
        while parent[a] != a:
            a = parent[a]
        return a
    adj = [[] for _ in range(n)]
    for e in sorted(range(len(arcs)), key=lambda k: -w[k]):
        i, j, _, _ = arcs[e]
        if root(i) != root(j):
            parent[root(i)] = root(j)
            adj[i].append((j, e))
            adj[j].append((i, e))
    def visit(i, par):
        for j, e in adj[i]:
            if j != par:
                visit(j, i)
                deficit = d[j] - net(n, arcs, g)[j]
                g[e] += deficit if arcs[e][1] == j else -deficit
    visit(0, -1)
    assert net(n, arcs, g) == d
    assert all(abs(a - f) <= width / 2 for a, f, width in zip(x, g, w))
    return g, bits


def bit_round(n, arcs, d, g, bits, T, p):
    def loss(e, a):
        cap = arcs[e][2]
        return (max(-a, 0) + max(a - cap, 0)
                + (max(p[e], 0) * max(a, 0)
                   + max(-p[e], 0) * max(cap - a, 0)) / T)
    def total():
        return sum(loss(e, a) for e, a in enumerate(g))
    assert total() <= .625 + 1e-8
    for j in range(bits, 0, -1):
        unit = F(1, 1 << j)
        left = {e for e, a in enumerate(g) if (a / unit) % 2}
        while left:
            start = v = arcs[min(left)][0]
            tour = []
            while True:
                e = min(k for k in left if v in arcs[k][:2])
                left.remove(e)
                i, h = arcs[e][:2]
                tour.append((e, unit if v == i else -unit))
                v = i + h - v
                if v == start:
                    break
            def price(sign):
                return sum(loss(e, g[e] + sign * a) for e, a in tour)
            sign = min((-1, 1), key=price)
            for e, a in tour:
                g[e] += sign * a
        assert net(n, arcs, g) == d and total() < 1
    assert all(a.denominator == 1 and 0 <= a <= e[2] for a, e in zip(g, arcs))
    return int(sum(a * e[3] for a, e in zip(g, arcs)))


def projected(n, arcs, d):
    m, q = len(arcs), 2 * len(arcs)
    delta = 1 / (4 * m)
    U = max(e[2] for e in arcs) + 2 * delta
    T = 1 / (U * max(1, max(abs(e[3]) for e in arcs)))
    P = [0.] * n
    H = q * (3 + ceil(log2(U / delta)))
    tau = .5
    cuts = [(S, [k for k, (i, j, u, c) in enumerate(arcs) if S[i] != S[j]])
            for S in product((0, 1), repeat=n) if 0 < sum(S) < n]
    steps = 0
    while True:
        moves = 0
        while True:
            x, w, p = price_response(arcs, P, T, delta)
            b = [v - a for v, a in zip(d, net(n, arcs, x))]
            ratio, side, cap = max(
                (sum(a for a, r in zip(b, S) if r) / sum(w[e] for e in E),
                 S, sum(w[e] for e in E)) for S, E in cuts)
            if ratio <= tau:
                break
            if moves + 1 > 4 * H / tau**2:
                return None, steps
            P = [v + (tau / 2) * s / cap for v, s in zip(P, side)]
            moves += 1
            steps += 1
        if T < 4 * m:
            P, T, H = [2 * a for a in P], T * 2, q
        elif tau > 1 / (16 * m):
            H, tau = q * tau**2, tau / 2
        else:
            g, bits = tree_repair(n, arcs, d, x, w)
            return bit_round(n, arcs, d, g, bits, T, p), steps


def main():
    rng = Random(23)
    runs = infeasible = steps = 0
    for n in (2, 3, 4):
        for run in range(24):
            pairs = [(i, i + 1) for i in range(n - 1)]
            extra = sorted(set(permutations(range(n), 2)) - set(pairs))
            pairs += rng.sample(extra, rng.randint(0, min(2, len(extra))))
            arcs = [(i, j, rng.randint(1, 3), rng.randint(-5, 5)) for i, j in pairs]
            # Extreme sends force tight capacities even on one-edge networks.
            witness = [rng.choice([0, u]) if run % 2 else rng.randint(0, u)
                       for _, _, u, _ in arcs]
            d = net(n, arcs, witness)
            if run % 4 == 0:
                d[0] = -1 - sum(u for i, j, u, c in arcs if i == 0)
                d[-1] = -sum(d[:-1])
            expected = optimum(n, arcs, d)
            got, count = projected(n, arcs, d)
            assert got == expected, (arcs, d, got, expected)
            runs += 1
            steps += count
            infeasible += got is None
    print(f"{runs} exhaustive optimum comparisons passed, {infeasible} infeasible, {steps} price updates")


if __name__ == "__main__":
    main()
