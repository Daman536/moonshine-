"""
Test the mixed-anchor hypothesis: the upper half and lower half of AZ(n)
may need DIFFERENT 2x2 anchor parities.

AZ(n) rows (by j): j = -n .. n-1, row width 2*min(j+n+1, n-j).
Upper half: j < 0.  Lower half: j >= 0.

We test: does there exist a pair (upper anchor, lower anchor) such that
AZ(n) is exactly a disjoint union of 2x2 blocks, with the anchor parity
allowed to differ between the two halves?
"""
import sys


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def blocks_of(n, ai, aj, jfilter):
    cells = cells_of(n)
    out = {}
    for u in range(-n, n):
        for v in range(-n, n):
            blk = frozenset({(2 * u + ai, 2 * v + aj),
                             (2 * u + ai + 1, 2 * v + aj),
                             (2 * u + ai, 2 * v + aj + 1),
                             (2 * u + ai + 1, 2 * v + aj + 1)})
            if blk <= cells and all(jfilter(j) for (_, j) in blk):
                out[(u, v)] = blk
    return out


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    print("=== Mixed-anchor test: upper half (j<0) vs lower half (j>=0) ===")
    for n in range(1, nmax + 1):
        cells = cells_of(n)
        found = []
        for ai_u in (0, 1):
            for aj_u in (0, 1):
                for ai_l in (0, 1):
                    for aj_l in (0, 1):
                        bu = blocks_of(n, ai_u, aj_u, lambda j: j < 0)
                        bl = blocks_of(n, ai_l, aj_l, lambda j: j >= 0)
                        union = set()
                        disjoint = True
                        for blk in list(bu.values()) + list(bl.values()):
                            if union & blk:
                                disjoint = False
                            union |= blk
                        if union == cells and disjoint:
                            found.append(((ai_u, aj_u), (ai_l, aj_l),
                                          len(bu), len(bl)))
        print(f"  n={n}: {len(found)} working (upper,lower) anchor pairs")
        for f in found[:4]:
            print(f"       upper={f[0]} lower={f[1]}  #upper_blocks={f[2]} #lower_blocks={f[3]}")


if __name__ == "__main__":
    main()
