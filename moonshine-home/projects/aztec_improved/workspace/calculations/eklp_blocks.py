"""
EKLP block experiment.

AZ(n) = cells (i,j) with |2i+1|+|2j+1| <= 2n.

Claim to test: AZ(n) is a disjoint union of 2x2 blocks
    B(u,v) = {(2u,2v),(2u+1,2v),(2u,2v+1),(2u+1,2v+1)}
and, for a tiling T of AZ(n), a block is FULL if both its dominoes are internal.
Then:
  (a) the number of tilings with no full block is 2^n  (EKLP "minimal tilings")
  (b) removing the dominoes in full blocks and sliding the rest gives a tiling of AZ(n-1)

We test (a) first -- it is the heart of the induction A(n) = 2^n A(n-1).
"""
import sys
from itertools import product


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def blocks_of(n):
    """Return dict (u,v) -> frozenset of 4 cells, only for blocks fully inside AZ(n)."""
    cells = cells_of(n)
    out = {}
    for u in range(-n, n):
        for v in range(-n, n):
            blk = frozenset({(2 * u, 2 * v), (2 * u + 1, 2 * v),
                             (2 * u, 2 * v + 1), (2 * u + 1, 2 * v + 1)})
            if blk <= cells:
                out[(u, v)] = blk
    return out


def check_block_decomposition(nmax):
    print("=== Block decomposition check ===")
    ok_all = True
    for n in range(1, nmax + 1):
        cells = cells_of(n)
        blks = blocks_of(n)
        union = set()
        disjoint = True
        for blk in blks.values():
            if union & blk:
                disjoint = False
            union |= blk
        covers = (union == cells)
        # block layout: rows of blocks
        rows = {}
        for (u, v) in blks:
            rows.setdefault(v, []).append(u)
        widths = [len(rows[v]) for v in sorted(rows)]
        print(f"  n={n:2d}  #blocks={len(blks):3d}  covers={covers}  disjoint={disjoint}"
              f"  block-row widths={widths}")
        ok_all = ok_all and covers and disjoint
    print(f"  ALL BLOCK DECOMPOSITIONS OK: {ok_all}")
    return ok_all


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


def full_blocks(tiling, blks):
    """Blocks whose 4 cells are covered by exactly 2 dominoes internal to the block."""
    internal = {}
    for d in tiling:
        a, b = tuple(d)
        # which block does this domino lie in?  both cells must share a block
        for key, blk in blks.items():
            if a in blk and b in blk:
                internal.setdefault(key, []).append(d)
                break
    return {k for k, ds in internal.items() if len(ds) == 2}


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    check_block_decomposition(nmax)

    print("\n=== Minimal tilings (no full block) vs 2^n ===")
    print(f"  {'n':>3} {'#tilings':>12} {'#minimal':>10} {'2^n':>8}  match")
    all_ok = True
    for n in range(1, nmax + 1):
        blks = blocks_of(n)
        ts = enumerate_tilings(n)
        minimal = sum(1 for T in ts if not full_blocks(T, blks))
        tgt = 2 ** n
        ok = (minimal == tgt)
        all_ok = all_ok and ok
        print(f"  {n:3d} {len(ts):12d} {minimal:10d} {tgt:8d}  {ok}")
    print(f"  ALL MINIMAL COUNTS = 2^n: {all_ok}")

    print("\n=== Distribution of #full blocks ===")
    for n in range(1, nmax + 1):
        blks = blocks_of(n)
        ts = enumerate_tilings(n)
        dist = {}
        for T in ts:
            k = len(full_blocks(T, blks))
            dist[k] = dist.get(k, 0) + 1
        print(f"  n={n}: " + ", ".join(f"{k}->{dist[k]}" for k in sorted(dist)))


if __name__ == "__main__":
    main()
