"""Enumerate every minimum sink side on small exact pruning networks.

This checks the two cut identities and all internal routing cut inequalities
after the choice of candidate blocks. It does not simulate the matching game.
"""

from collections import Counter
from random import Random


def check_pruning():
    random = Random(15034)
    cases = positive = split = 0
    for k in range(2, 9):
        vertices = range(k)
        sets = [{i for i in vertices if mask >> i & 1} for mask in range(2**k)]
        for _ in range(160):
            edges = [(i, j, random.randint(1, 80))
                     for i in vertices for j in vertices
                     if i < j and (j == i + 1 or random.randrange(3) == 0)]
            old = [random.randrange(random.randrange(2, k + 1)) for _ in vertices]
            candidate = [random.randrange(random.randrange(2, k + 1)) for _ in vertices]

            def crossing(partition):
                degree = Counter()
                for i, j, weight in edges:
                    if partition[i] != partition[j]:
                        degree[i] += weight
                        degree[j] += weight
                return degree

            d = crossing(old)
            r = crossing(candidate)

            def cut(kept):
                # Multiply all capacities by four, including d(v)/4.
                supply = sum(r[i] for i in kept)
                excluded = sum(d[i] for i in vertices if i not in kept)
                boundary = sum(w for i, j, w in edges
                               if candidate[i] == candidate[j]
                               and ((i in kept) != (j in kept)))
                return 4 * (supply + boundary) + excluded

            best = min(map(cut, sets))
            for kept in sets:
                if cut(kept) != best:
                    continue
                new = [(1, candidate[i]) if i in kept else (0, old[i])
                       for i in vertices]
                updated = crossing(new)
                assert (4 * sum(updated[i] for i in kept)
                        + sum(d[i] for i in vertices if i not in kept) == best)
                assert 4 * sum(updated.values()) <= 10 * best
                for cut_side in sets:
                    inside = kept & cut_side
                    boundary = sum(w for i, j, w in edges
                                   if candidate[i] == candidate[j]
                                   and i in kept and j in kept
                                   and ((i in cut_side) != (j in cut_side)))
                    assert (4 * sum(updated[i] for i in inside)
                            <= sum(d[i] for i in inside) + 4 * boundary)
                cases += 1
                positive += any(updated[i] for i in kept)
                split += any(i in kept and j not in kept and candidate[i] == candidate[j]
                             for i in vertices for j in vertices)
    print(cases, "exact minimum sink sides,", positive, "with positive retained demand,",
          split, "splitting a candidate")


if __name__ == "__main__":
    check_pruning()
