"""Search for removable domino subsets: which S subset of a tiling T of AZ(n)
has the property that cells(T) \\ cells(S), up to translation, equals AZ(n-1)?

Also test the EKLP-style hypothesis directly: implement destruction+slide and
check the output is a tiling of AZ(n-1).
"""
import sys
from itertools import combinations

def cells_of(n):
    out = set()
    for i in range(-n, n):
        for j in range(-n, n):
            if abs(2*i+1) + abs(2*j+1) <= 2*n:
                out.add((i, j))
    return out

def tilings(n):
    cells = cells_of(n)
    order = sorted(cells)
    res = []
    def rec(covered, doms):
        cur = None
        for c in order:
            if c not in covered:
                cur = c
                break
        if cur is None:
            res.append(frozenset(doms))
            return
        i, j = cur
        for nb in ((i+1, j), (i, j+1)):
            if nb in cells and nb not in covered:
                rec(covered | {cur, nb}, doms + [frozenset((cur, nb))])
    rec(frozenset(), [])
    return res

def normalize(S):
    mi = min(c[0] for c in S); mj = min(c[1] for c in S)
    return frozenset((c[0]-mi, c[1]-mj) for c in S)

def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    T = tilings(n)
    target = normalize(cells_of(n-1))
    print("n =", n, "|T| =", len(T), " target = AZ(%d) normalized" % (n-1))
    print("target cells:", sorted(target))
    print()
    # For each tiling, find all subsets S with |S| = 2n such that
    # cells(T) \ cells(S) normalizes to AZ(n-1).
    for idx, t in enumerate(T):
        doms = sorted(t, key=lambda d: sorted(d))
        allcells = set()
        for d in doms:
            allcells |= set(d)
        hits = []
        for S in combinations(doms, 2*n):
            rem = set(allcells)
            for d in S:
                rem -= set(d)
            if normalize(rem) == target:
                hits.append(S)
        print("tiling %d: %d removable subsets of size %d" % (idx, len(hits), 2*n))
        for S in hits:
            print("    S =", [tuple(sorted(d)) for d in S])
    print()
    # summary: which dominoes appear in some removable subset?
    from collections import Counter
    cnt = Counter()
    for idx, t in enumerate(T):
        doms = sorted(t, key=lambda d: sorted(d))
        allcells = set()
        for d in doms:
            allcells |= set(d)
        for S in combinations(doms, 2*n):
            rem = set(allcells)
            for d in S:
                rem -= set(d)
            if normalize(rem) == target:
                for d in S:
                    cnt[tuple(sorted(d))] += 1
    print("dominoes appearing in some removable subset (count):")
    for d, c in sorted(cnt.items()):
        print("   ", d, c)

if __name__ == "__main__":
    main()
