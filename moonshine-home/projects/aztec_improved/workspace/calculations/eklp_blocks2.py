"""
EKLP block experiment, v2 -- fix the block offset.

AZ(n) = cells (i,j) with |2i+1|+|2j+1| <= 2n, i.e. i,j in [-n, n-1].

v1 used blocks anchored at even coordinates (2u,2v) -- WRONG, those cells
are not in AZ(n).  The cells of AZ(n) live at odd lattice positions, so the
natural 2x2 blocks are anchored at ODD coordinates:

    B(u,v) = {(2u+1,2v+1), (2u+2,2v+1), (2u+1,2v+2), (2u+2,2v+2)}

We test all four anchor parities and report which (if any) tiles AZ(n) exactly.
"""
import sys


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def blocks_of(n, ai, aj):
    """2x2 blocks anchored at (2u+ai, 2v+aj) for ai,aj in {0,1}."""
    cells = cells_of(n)
    out = {}
    for u in range(-n, n):
        for v in range(-n, n):
            blk = frozenset({(2 * u + ai, 2 * v + aj),
                             (2 * u + ai + 1, 2 * v + aj),
                             (2 * u + ai, 2 * v + aj + 1),
                             (2 * u + ai + 1, 2 * v + aj + 1)})
            if blk <= cells:
                out[(u, v)] = blk
    return out


def check_all_offsets(nmax):
    print("=== Which 2x2 anchor parity tiles AZ(n)? ===")
    for ai in (0, 1):
        for aj in (0, 1):
            print(f"\n  anchor parity (ai,aj)=({ai},{aj})")
            for n in range(1, nmax + 1):
                cells = cells_of(n)
                blks = blocks_of(n, ai, aj)
                union = set()
                disjoint = True
                for blk in blks.values():
                    if union & blk:
                        disjoint = False
                    union |= blk
                covers = (union == cells)
                rows = {}
                for (u, v) in blks:
                    rows.setdefault(v, []).append(u)
                widths = [len(rows[v]) for v in sorted(rows)]
                print(f"    n={n:2d} #blocks={len(blks):3d} covers={covers} "
                      f"disjoint={disjoint} block-row widths={widths}")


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
    internal = {}
    for d in tiling:
        a, b = tuple(d)
        for key, blk in blks.items():
            if a in blk and b in blk:
                internal.setdefault(key, []).append(d)
                break
    return {k for k, ds in internal.items() if len(ds) == 2}


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    check_all_offsets(nmax)

    # find the offset that works
    good = None
    for ai in (0, 1):
        for aj in (0, 1):
            ok = True
            for n in range(1, nmax + 1):
                cells = cells_of(n)
                blks = blocks_of(n, ai, aj)
                union = set()
                for blk in blks.values():
                    union |= blk
                if union != cells:
                    ok = False
                    break
            if ok:
                good = (ai, aj)
    print(f"\n=== Working anchor parity: {good} ===")
    if good is None:
        print("  NO 2x2 block decomposition of AZ(n) exists with any anchor parity.")
        return

    ai, aj = good
    print("\n=== Minimal tilings (no full block) vs 2^n ===")
    print(f"  {'n':>3} {'#tilings':>12} {'#minimal':>10} {'2^n':>8}  match")
    for n in range(1, nmax + 1):
        blks = blocks_of(n, ai, aj)
        ts = enumerate_tilings(n)
        minimal = sum(1 for T in ts if not full_blocks(T, blks))
        tgt = 2 ** n
        print(f"  {n:3d} {len(ts):12d} {minimal:10d} {tgt:8d}  {minimal == tgt}")

    print("\n=== Distribution of #full blocks ===")
    for n in range(1, nmax + 1):
        blks = blocks_of(n, ai, aj)
        ts = enumerate_tilings(n)
        dist = {}
        for T in ts:
            k = len(full_blocks(T, blks))
            dist[k] = dist.get(k, 0) + 1
        print(f"  n={n}: " + ", ".join(f"{k}->{dist[k]}" for k in sorted(dist)))


if __name__ == "__main__":
    main()
