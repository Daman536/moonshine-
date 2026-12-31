# -*- coding: utf-8 -*-
r"""
probe_eklp82: EKLP with the FOUR-QUADRANT coloring, brute-forced.

Established by hand at n=1 (see conversation):
  - The quadrant coloring must be  black(i,j) = ((i+j)%2==0) XOR (i>=0) XOR (j>=0)
    (flip NE and SW quadrants); the other phase kills the vertical AD(1)
    tiling (both dominoes monochromatic -> unfixable).
  - "Bad" domino = monochromatic under this coloring (only midline-crossing
    dominoes can be bad; none exist at n=1, consistent with d=0 needed).

Searched here: the slide table  key = (orientation, quadrant of black cell)
-> mv in the 8 neighbour directions {(+-1,0),(0,+-1),(+-1,+-1)}.
Staged exhaustive search:
  stage n=1: pins keys (H,NW),(H,SE),(V,SE),(V,NW)  (4096 tables)
  stage n=2: pins the remaining 4 keys              (4096 per survivor)
  stage n=3: confirmation
Criterion per tiling: delete bad, slide rest; images disjoint inside
AD(n+1); count_tilings(holes) == 2^(n+1); global images distinct and
count == A(n+1) (bijection).
"""

import sys
from itertools import product

DIRS = [(1, 0), (-1, 0), (0, 1), (0, -1),
        (1, 1), (1, -1), (-1, 1), (-1, -1)]

QUADS = [(0, 0), (0, 1), (1, 0), (1, 1)]  # (west?, south?) -> (i<0?, j<0?)


def cells2(n):
    return [(i, j) for i in range(-n, n + 1) for j in range(-n, n + 1)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


def all_tilings(n):
    cs = cells2(n)
    res = []

    def rec(rem, cur):
        if not rem:
            res.append(frozenset(cur))
            return
        a = min(rem)
        for di, dj in ((1, 0), (0, 1)):
            b = (a[0] + di, a[1] + dj)
            if b in rem:
                rec(rem - {a, b}, cur | {frozenset((a, b))})

    rec(frozenset(cs), frozenset())
    return res


def is_black(c):
    (i, j) = c
    return ((i + j) % 2 == 0) ^ (i >= 0) ^ (j >= 0)


def img_of(d, mv):
    return frozenset((c[0] + mv[0], c[1] + mv[1]) for c in d)


def count_tilings(holes):
    hs = frozenset(holes)
    if not hs:
        return 1
    memo = {}

    def rec(rem):
        if not rem:
            return 1
        if rem in memo:
            return memo[rem]
        x = min(rem)
        tot = 0
        for di, dj in ((1, 0), (0, 1)):
            y = (x[0] + di, x[1] + dj)
            if y in rem:
                tot += rec(rem - {x, y})
        memo[rem] = tot
        return tot

    return rec(hs)


def hole_fillings(holes):
    hs = frozenset(holes)
    out = []

    def rec(rem, cur):
        if not rem:
            out.append(frozenset(cur))
            return
        x = min(rem)
        for di, dj in ((1, 0), (0, 1)):
            y = (x[0] + di, x[1] + dj)
            if y in rem:
                rec(rem - {x, y}, cur | {frozenset((x, y))})

    rec(hs, set())
    return out


def is_tiling(img, cs):
    occ = frozenset().union(*img) if img else frozenset()
    if len(occ) != 2 * len(img) or occ != cs:
        return False
    for d in img:
        (p, q) = sorted(d)
        if abs(p[0] - q[0]) + abs(p[1] - q[1]) != 1:
            return False
    return True


def domino_key(d):
    """(orientation, quadrant) from the domino's black cell."""
    (p, q) = sorted(d)
    blk = p if is_black(p) else q
    wht = q if is_black(p) else p
    if blk is wht or is_black(wht) == is_black(blk):
        return None  # monochromatic -> bad
    wi = 0 if blk[0] < 0 else 1   # west / east
    wj = 0 if blk[1] < 0 else 1   # south / north
    orient = 'H' if p[0] == q[0] else 'V'
    return (orient, wi, wj)


def run_stage(n, table, Cn1, expect_fill, An1, collect=True):
    """Run delete+slide on all tilings of AD(n) with the given 8-key table.
    Returns (ok, info) where info has first_fail and images if collect."""
    all_imgs = []
    first_fail = None
    for t in all_tilings(n):
        kept = []
        badn = 0
        okdom = True
        for d in t:
            key = domino_key(d)
            if key is None:
                badn += 1
                continue
            mv = table[key]
            kept.append(img_of(d, mv))
        occ = frozenset().union(*kept) if kept else frozenset()
        if len(occ) != 2 * len(kept) or not occ <= Cn1:
            if first_fail is None:
                first_fail = ('geom', t, badn)
            return False, first_fail, None
        holes = Cn1 - occ
        if count_tilings(holes) != expect_fill:
            if first_fail is None:
                first_fail = ('holes', t, badn, sorted(holes))
            return False, first_fail, None
        if collect:
            base = frozenset(kept)
            for f in hole_fillings(holes):
                all_imgs.append(base | f)
    if collect:
        uniq = len(set(all_imgs))
        valid = all(is_tiling(x, Cn1) for x in all_imgs)
        if uniq != An1 or not valid:
            return False, ('bij:%d' % uniq, None, None, None), None
    return True, None, (all_imgs if collect else None)


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    # ---- stage n=1: pin (H,NW),(H,SE),(V,SE),(V,NW); others fixed arbitrarily
    free_keys = [('H', 0, 1), ('H', 1, 0), ('V', 1, 0), ('V', 0, 1)]
    fixed_keys = [('H', 0, 0), ('H', 1, 1), ('V', 0, 0), ('V', 1, 1)]
    C2 = frozenset(cells2(2))
    surv1 = []
    for combo in product(range(8), repeat=4):
        table = {}
        for k, di in zip(free_keys, combo):
            table[k] = DIRS[di]
        for k in fixed_keys:
            table[k] = (0, 0)
        ok, ff, _ = run_stage(1, table, C2, 4, 8)
        if ok:
            surv1.append(dict(table))
    print('stage n=1 survivors: %d' % len(surv1))
    if not surv1:
        return
    # ---- stage n=2: pin remaining 4 keys
    C3 = frozenset(cells2(3))
    surv2 = []
    shown = 0
    for tab1 in surv1:
        for combo in product(range(8), repeat=4):
            table = dict(tab1)
            for k, di in zip(fixed_keys, combo):
                table[k] = DIRS[di]
            ok, ff, _ = run_stage(2, table, C3, 8, 64)
            if ok:
                surv2.append(dict(table))
        shown += 1
        if shown % 50 == 0:
            print('  ...%d/%d base tables done, surv2=%d' % (shown, len(surv1), len(surv2)))
    print('stage n=2 survivors: %d' % len(surv2))
    if not surv2:
        return
    # ---- stage n=3
    C4 = frozenset(cells2(4))
    surv3 = []
    for idx, table in enumerate(surv2):
        ok, ff, _ = run_stage(3, table, C4, 16, 1024)
        if ok:
            surv3.append(dict(table))
        if (idx + 1) % 200 == 0:
            print('  ...%d/%d checked, surv3=%d' % (idx + 1, len(surv2), len(surv3)))
    print('stage n=3 survivors: %d' % len(surv3))
    for t in surv3[:5]:
        print('  table: %s' % {k: t[k] for k in sorted(t)})


if __name__ == '__main__':
    main()
