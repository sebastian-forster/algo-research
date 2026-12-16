"""Finite diagnostics for the cut and optimal-face arguments. Standard library only."""
import itertools as it
import random
from fractions import Fraction as F
from collections import defaultdict, Counter


def check_scores():
    rng = random.Random(16589)
    modes = Counter()
    for trial in range(3000):
        k = rng.randint(2, 28)
        a = [1 << rng.randrange(13 if trial % 2 else 3) for _ in range(k)]
        B = sum(a)
        b = B.bit_length() + 4
        # Exact integer distances after multiplication by total mass.
        pts = [tuple(rng.randrange(1 << rng.randrange(8)) for _ in range(2))
               for _ in range(k)]
        total = [sum(w*z[j] for w,z in zip(a,pts)) for j in range(2)]
        r2 = [sum((B*p[j]-total[j])**2 for j in range(2)) for p in pts]
        d2 = [[B**2*sum((x-y)**2 for x,y in zip(p,q)) for p in pts] for q in pts]
        psi = sum(x*y for x,y in zip(a,r2))
        if not psi:
            continue
        def weight(S):
            return sum(a[i] for i in S)
        Z = {i for i in range(k) if r2[i]}
        blocks = []
        seen = set()
        while Z:
            c = max(Z, key=lambda i:r2[i])
            ball = lambda j: {i for i in Z if d2[c][i]*(4*b)**2 <= j*j*r2[c]}
            j = 0
            while weight(ball(j+1)) > 2*weight(ball(j)):
                j += 1
            assert j <= b
            core = ball(j)
            N = {i for i in range(k) if min(d2[i][v] for v in core)*(8*b)**2 < r2[c]}
            assert seen.isdisjoint(N)
            seen.update(N)
            Z -= ball(j+1)
            blocks.append((c,weight(core)*r2[c],N))
        proxy = lambda A:sum(x[1] for x in A)
        assert 2*proxy(blocks) >= psi
        mass = 0
        groups = [blocks]
        for j,(_,_,N) in enumerate(blocks):
            mass += weight(N)
            if 2*mass > B:
                groups = [blocks[:j],blocks[j:j+1],blocks[j+1:]]
                break
        chosen = max(groups,key=proxy)
        assert 6*proxy(chosen) >= psi
        if sum(2*weight(x[2]) for x in chosen) <= B:
            modes["light"] += 1
            assert 384*proxy(chosen) >= 64*psi
        else:
            assert len(chosen)==1
            modes["heavy"] += 1
            c,_,N = chosen[0]
            assert all(4*d2[i][c] <= r2[c] for i in N)
            assert 2*weight({i for i in range(k) if d2[i][c]>r2[c]}) < B
            assert 6*B*r2[c] >= psi
    print("Scores, 3000 draws, nonconstant cases", dict(modes))


def check_faces():
    # Complete directed triangle with both orientations. Enumerate integral
    # original solutions. Solve the tier instance by residual cycle cancellation.
    V = range(3)
    arcs = list(it.permutations(V, 2))
    K, W = 64, 4
    fs = defaultdict(list)
    for f in it.product(range(2),repeat=6):
        d = tuple(sum(((v==i)-(u==i))*z for z,(u,v) in zip(f,arcs)) for i in V)
        fs[d].append(f)
    count = ties = 0
    for c in it.product((-1,0,1), repeat=6):
        for flows in fs.values():
            cost = lambda x:sum(y*z for y,z in zip(x,c))
            best = min(map(cost,flows))
            S = [f for f in flows if cost(f)==best]
            ties += len(S)>1
            count += 1
            y = [K*z for z in flows[0]]
            for _ in range(1000):
                res = {}
                for i,(u,v) in enumerate(arcs):
                    for step in (1,-1):
                        l = y[i] if step==1 else K-y[i]
                        if l==K:
                            continue
                        delta = -1 if l==0 else int(l==K-1)
                        edge = (u,v) if step==1 else (v,u)
                        option = (W*step*c[i]+delta,i,step,1 if delta else K-l-1)
                        res[edge] = min(res.get(edge,option),option)
                for seq in ((0,1),(1,2),(2,0),(0,1,2),(0,2,1)):
                    cycle = list(zip(seq,seq[1:]+seq[:1]))
                    if all(e in res for e in cycle) and sum(res[e][0] for e in cycle)<0:
                        step = min(res[e][-1] for e in cycle)
                        for e in cycle:
                            _,i,d,_ = res[e]
                            y[i] += step*d
                        break
                else:
                    break
            else:
                raise RuntimeError("iteration limit")
            assert cost(y)==K*best
            p = [0]*3
            for _ in range(2):
                for (u,v),(z,*_) in res.items():
                    p[v] = min(p[v],p[u]+z)
            assert all(p[v]-p[u]<=res[u,v][0] for u,v in res)
            for i,(u,v) in enumerate(arcs):
                s = W*c[i]-p[v]+p[u]
                assert (y[i]==0)==(s>0)==all(f[i]==0 for f in S)
                assert (y[i]==K)==(s<0)==all(f[i]==1 for f in S)
    print("Triangle cases",count,"with ties",ties)


def check_shift():
    # Exhaust a signed grid with coincident breakpoints, wrap-around and ties.
    # For each ordered residual arc, try the smallest admissible integer cost.
    from math import floor
    total = 0
    grid = (F(-4, 3), F(-1), F(-7, 8), F(0), F(1, 8), F(1, 3), F(7, 4), F(2))
    for n in range(1, 5):
        for h in it.product(grid, repeat=n):
            points = sorted({(-x) % 1 for x in h})
            pairs = zip(points, points[1:] + [points[0] + 1])
            a, b = max(pairs, key=lambda p:p[1] - p[0])
            shift = (a + b)/2
            y = [x + shift for x in h]
            assert all(F(1, 2*n) <= x % 1 <= 1 - F(1, 2*n) for x in y)
            for u, v in it.permutations(range(n), 2):
                cost = floor(h[v] - h[u] - F(1, n+1)) + 1
                assert cost - floor(y[v]) + floor(y[u]) >= 0
            total += 1
    print("Rounding, signed price vectors", total)


if __name__ == "__main__":
    check_scores()
    check_faces()
    check_shift()
