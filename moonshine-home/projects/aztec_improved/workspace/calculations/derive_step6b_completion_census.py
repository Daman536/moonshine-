#!/usr/bin/env python3
"""
derive_step6b_completion_census.py  (fixes the |S| labelling of derive_step6)

For AZ(n+1), enumerate ALL partial tilings S (sets of pairwise disjoint
dominoes) and histogram the number of completions #T(AZ(n+1) \\ union(S)) by the
true size |S|.  Report, in particular, every S with exactly 2^(n+1) completions
(the necessary shape for a "keep S(T), fill the rest" mechanism), and print
those S explicitly for the sizes that matter.

Reason this matters: a mechanism of the form
      T  |-->  (kept partial tiling S(T))  +  (filling of the rest)
requires, for every tiling T of AZ(n), a canonical S(T) with exactly 2^(n+1)
completions, and the completion sets over all T must partition T(AZ(n+1)).
"""
import sys
from collections import defaultdict

_MEMO = {}


def cells(n):
    return sorted((i, j) for i in range(-n, n + 1) for j in range(-n, n + 1)
                  if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n)


def adj_dominoes(n):
    cs = set(cells(n))
    out = []
    for (i, j) in sorted(cs):
        for (di, dj) in ((1, 0), (0, 1)):
            q = (i + di, j + dj)
            if q in cs:
                out.append(frozenset(((i, j), q)))
    return out


def region_tilings(R):
    got = _MEMO.get(R)
    if got is not None:
        return got
    if not R:
        out = (frozenset(),)
    else:
        c = min(R)
        acc = []
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (c[0] + di, c[1] + dj)
            if q in R:
                for rest in region_tilings(R - {c, q}):
                    acc.append(rest | frozenset([frozenset((c, q))]))
        out = tuple(acc)
    _MEMO[R] = out
    return out


def census(n):
    """n is the order of the diamond being partially tiled."""
    allcells = set(cells(n))
    doms = adj_dominoes(n)
    hist = defaultdict(lambda: defaultdict(int))
    good = defaultdict(list)
    target = 2 ** n           # the factor we would need: 2^(order)
    tot = 0

    def rec(start, used, chosen):
        nonlocal tot
        R = frozenset(allcells - used)
        nt = len(region_tilings(R))
        hist[len(chosen)][nt] += 1
        tot += 1
        if nt == target:
            good[len(chosen)].append(tuple(sorted(tuple(sorted(tuple(d))) for d in chosen)))
        for idx in range(start, len(doms)):
            D = doms[idx]
            a, b = tuple(D)
            if a not in used and b not in used:
                rec(idx + 1, used | {a, b}, chosen + [D])

    rec(0, set(), [])
    print("=" * 72)
    print("COMPLETION CENSUS of AZ(%d): %d cells, %d candidate dominoes, %d partial tilings"
          % (n, len(allcells), len(doms), tot))
    for k in sorted(hist):
        print("  |S|=%2d : #completions histogram %s"
              % (k, dict(sorted(hist[k].items()))))
    print("  partial tilings with exactly 2^%d = %d completions, by |S|: %s"
          % (n, target, {k: len(v) for k, v in sorted(good.items())}))
    for k in sorted(good):
        for S in good[k][:40]:
            print("      |S|=%d  S=%s" % (k, list(S)))
    return good


def main():
    sys.setrecursionlimit(100000)
    census(2)
    census(3)


if __name__ == "__main__":
    main()
