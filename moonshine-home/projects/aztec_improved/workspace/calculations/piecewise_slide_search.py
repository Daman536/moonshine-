"""
Piecewise slide search for the EKLP destruction map.

The uniform-shift model in bad_domino_search.py failed for a structural
reason: AZ(n) has 2n(n+1) cells and AZ(n-1) has 2n(n-1), so 4n cells
(= 2n dominoes) must be removed, and a uniform translation cannot change
a radius-n diamond into a radius-(n-1) diamond.

The genuine EKLP slide is piecewise: dominoes slide toward the centre
along the four diagonal directions, and the map is the identity in a
central region.  Here we model the slide as a map on CELLS

    phi : cells(AZ(n)) -> cells(AZ(n-1))  (surjective, 4n-to-... )

and require that phi maps every domino of the kept set onto a domino.

Concretely we test the "diagonal push" family: for a cell (i,j) with
t = i+j, push it one step toward the centre along the direction that
reduces |2i+1|+|2j+1|, but only when the cell lies in the outer ring
|2i+1|+|2j+1| > 2n-2.

We test all 2^4 choices of which of the four sides get pushed, and all
choices of which domino classes are "bad", and check the two EKLP
requirements:
   (R1) #tilings with no bad domino == 2^n
   (R2) remove bad dominoes, apply phi to the rest, get a tiling of AZ(n-1)
"""

import sys
from itertools import product

def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}

def check_region(n):
    c = cells_of(n)
    rows = {}
    for (i, j) in c:
        rows.setdefault(j, []).append(i)
    widths = [len(rows[j]) for j in sorted(rows)]
    expect = [2 * k for k in range(1, n + 1)] + [2 * k for k in range(n, 0, -1)]
    return len(c) == 2 * n * (n + 1) and len(rows) == 2 * n and widths == expect

def enumerate_tilings(n):
    cells = cells_of(n)
    order = sorted(cells)
    covered = set(); out = []; cur = []
    def rec(k):
        while k < len(order) and order[k] in covered:
            k += 1
        if k == len(order):
            out.append(frozenset(cur)); return
        i, j = order[k]
        for di, dj in ((1, 0), (0, 1)):
            nb = (i + di, j + dj)
            if nb in cells and nb not in covered:
                covered.add((i, j)); covered.add(nb)
                cur.append(frozenset({(i, j), nb}))
                rec(k + 1)
                cur.pop()
                covered.discard((i, j)); covered.discard(nb)
    rec(0)
    return out

def domino_class(d):
    a, b = sorted(d)
    if a[1] == b[1]:
        return ('H', a[1] % 2)
    return ('V', a[0] % 2)

CLASSES = [('H', 0), ('H', 1), ('V', 0), ('V', 1)]

# ---------------------------------------------------------------- cell map

def make_phi(n, sides):
    """sides = (pushE, pushW, pushN, pushS) booleans.
    A cell in the outer ring is pushed one step inward along an enabled side."""
    inner = cells_of(n - 1)
    def phi(c):
        if c in inner:
            return c
        i, j = c
        # candidate inward steps
        cands = []
        if sides[0]: cands.append((i - 1, j))   # push west (toward centre from east)
        if sides[1]: cands.append((i + 1, j))   # push east
        if sides[2]: cands.append((i, j - 1))   # push south
        if sides[3]: cands.append((i, j + 1))   # push north
        for d in cands:
            if d in inner:
                return d
        return None
    return phi

def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    for n in range(1, nmax + 1):
        assert check_region(n), f"region model broken at n={n}"
    print("region model OK for n=1..%d" % nmax)

    for n in range(2, nmax + 1):
        tilings = enumerate_tilings(n)
        target = cells_of(n - 1)
        print(f"\n=== n={n}: {len(tilings)} tilings, target {len(target)} cells ===")

        # R1: is there ANY bad-set giving 2^n minimal tilings?
        best = []
        for mask in range(1, 16):
            S = {CLASSES[b] for b in range(4) if mask >> b & 1}
            cnt = sum(1 for T in tilings if all(domino_class(d) not in S for d in T))
            best.append((cnt, mask))
        best.sort(reverse=True)
        print("  R1 top minimal-tiling counts (need 2^n=%d):" % (2 ** n))
        for cnt, mask in best[:4]:
            names = ",".join(f"{o}{p}" for b, (o, p) in enumerate(CLASSES) if mask >> b & 1)
            print(f"     S={{{names:14s}}} count={cnt}")

        # R2: piecewise slide
        print("  R2 piecewise-slide search:")
        found = False
        for mask in range(1, 16):
            S = {CLASSES[b] for b in range(4) if mask >> b & 1}
            for sides in product((False, True), repeat=4):
                phi = make_phi(n, sides)
                good = True
                for T in tilings:
                    kept = [d for d in T if domino_class(d) not in S]
                    moved = []
                    for d in kept:
                        img = {phi(c) for c in d}
                        if None in img or len(img) != 2:
                            good = False; break
                        moved.append(frozenset(img))
                    if not good: break
                    seen = set()
                    ok = True
                    for d in moved:
                        for c in d:
                            if c in seen: ok = False; break
                            seen.add(c)
                        if not ok: break
                    if not ok or seen != target:
                        good = False; break
                if good:
                    names = ",".join(f"{o}{p}" for b, (o, p) in enumerate(CLASSES) if mask >> b & 1)
                    print(f"     SUCCESS S={{{names}}} sides={sides}")
                    found = True
        if not found:
            print("     none")

if __name__ == "__main__":
    main()
