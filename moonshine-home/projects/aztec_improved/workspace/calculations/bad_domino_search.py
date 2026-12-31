"""
Search for the EKLP "bad domino" rule and the slide map, empirically.

Region model: cells (i,j) with |2i+1| + |2j+1| <= 2n.
  - AZ(1) = {(0,0),(1,0),(0,1),(1,1)}  (a 2x2 block, area 4)  -- check below.
  - AZ(n-1) subset of AZ(n).

Domino types: horizontal (same j) classified by j mod 2;
              vertical   (same i) classified by i mod 2.
Four classes: H0, H1, V0, V1.

Experiment:
  For each subset S of the 4 classes ("bad" classes), and each of the 16
  sign choices (sx0,sx1,sy0,sy1) for the slide, check whether
      remove all dominoes in S, then slide the rest,
  maps EVERY tiling of AZ(n) onto a tiling of AZ(n-1).

Also report, for each S, the number of tilings of AZ(n) containing no
domino of a class in S (the "minimal" tilings).  EKLP predicts 2^n.
"""

import sys
from itertools import product

# ---------------------------------------------------------------- region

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
    return (len(c) == 2 * n * (n + 1), len(rows) == 2 * n, widths == expect, widths)


# ---------------------------------------------------------------- tilings

def enumerate_tilings(n):
    cells = cells_of(n)
    order = sorted(cells)
    covered = set()
    out = []
    cur = []

    def rec(k):
        while k < len(order) and order[k] in covered:
            k += 1
        if k == len(order):
            out.append(frozenset(cur))
            return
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


# ---------------------------------------------------------------- types

def domino_class(d):
    a, b = sorted(d)
    if a[1] == b[1]:          # horizontal: same j
        return ('H', a[1] % 2)
    else:                      # vertical: same i
        return ('V', a[0] % 2)


CLASSES = [('H', 0), ('H', 1), ('V', 0), ('V', 1)]


def slide(d, sx0, sx1, sy0, sy1):
    a, b = sorted(d)
    if a[1] == b[1]:
        dx = sx0 if a[1] % 2 == 0 else sx1
        return frozenset({(a[0] + dx, a[1]), (b[0] + dx, b[1])})
    else:
        dy = sy0 if a[0] % 2 == 0 else sy1
        return frozenset({(a[0], a[1] + dy), (b[0], b[1] + dy)})


def is_tiling_of(dominoes, target):
    seen = set()
    for d in dominoes:
        for c in d:
            if c in seen:
                return False
            seen.add(c)
    return seen == target


# ---------------------------------------------------------------- main

def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 4

    print("=== region sanity ===")
    for n in range(1, nmax + 1):
        ok_area, ok_rows, ok_w, w = check_region(n)
        print(f"n={n:2d} area_ok={ok_area} rows_ok={ok_rows} widths_ok={ok_w} widths={w}")

    for n in range(2, nmax + 1):
        tilings = enumerate_tilings(n)
        target = cells_of(n - 1)
        print(f"\n=== n={n}: {len(tilings)} tilings of AZ({n}); target AZ({n-1}) has {len(target)} cells ===")

        # --- minimal-tiling counts for each bad-set S
        print("  bad-set S -> #tilings with no domino in S   (EKLP predicts 2^n = %d)" % (2 ** n))
        for mask in range(1, 16):
            S = {CLASSES[b] for b in range(4) if mask >> b & 1}
            cnt = sum(1 for T in tilings if all(domino_class(d) not in S for d in T))
            names = ",".join(f"{o}{p}" for (o, p) in sorted(S))
            flag = "  <== 2^n" if cnt == 2 ** n else ""
            print(f"    S={{{names:14s}}} count={cnt:6d}{flag}")

        # --- slide search
        print("  slide search: (S, signs) such that remove-S + slide maps ALL tilings onto AZ(n-1)")
        hits = []
        for mask in range(1, 16):
            S = {CLASSES[b] for b in range(4) if mask >> b & 1}
            for sx0, sx1, sy0, sy1 in product((1, -1), repeat=4):
                good = True
                for T in tilings:
                    kept = [d for d in T if domino_class(d) not in S]
                    moved = [slide(d, sx0, sx1, sy0, sy1) for d in kept]
                    if not is_tiling_of(moved, target):
                        good = False
                        break
                if good:
                    names = ",".join(f"{o}{p}" for (o, p) in sorted(S))
                    hits.append((names, (sx0, sx1, sy0, sy1)))
        if hits:
            for names, sg in hits:
                print(f"    SUCCESS  S={{{names}}}  signs(sx0,sx1,sy0,sy1)={sg}")
        else:
            print("    no (S, signs) pair works with this slide model")


if __name__ == "__main__":
    main()
