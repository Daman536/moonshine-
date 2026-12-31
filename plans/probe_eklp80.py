# -*- coding: utf-8 -*-
r"""
probe_eklp80: PURE perpendicular swap with the RELAXED hole criterion.

Hypothesis: the EKLP shuffle is just "every domino slides one step
perpendicular to its axis, in the direction of its black square"
(mv = rotate90(wht - blk)), with NO exceptions and NO deletions.
The images are disjoint and inside AD(n+1); the holes form SOME region
(not necessarily n+1 disjoint 2x2 blocks) whose number of domino-tilings
is exactly 2^(n+1); and the global map
    (tiling t of AD(n), hole-filling) -> tiling of AD(n+1)
is a bijection, i.e. sum over t of #Tilings(holes(t)) = A(n+1) and all
results distinct.

Checks for n = 1..maxn:
  1. every image set: disjoint, inside AD(n+1)
  2. #domino-tilings of holes(t) == 2^(n+1) for every t
  3. global: images (moved dominoes + each hole filling) distinct,
     count == A(n+1), each a valid tiling of AD(n+1)
"""

import sys
from itertools import product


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


def swap_mv(d, n):
    blk = wht = None
    for c in d:
        if (c[0] + c[1] + n) % 2 == 0:
            blk = c
        else:
            wht = c
    return (wht[1] - blk[1], wht[0] - blk[0])


def img_of(d, mv):
    return frozenset((a[0] + mv[0], a[1] + mv[1]) for a in d)


def count_tilings(holes):
    """Number of domino tilings of the cell set `holes`."""
    hs = frozenset(holes)
    if not hs:
        return 1
    memo = {}

    def rec(rem):
        if not rem:
            return 1
        if rem in memo:
            return memo[rem]
        a = min(rem)
        tot = 0
        for di, dj in ((1, 0), (0, 1)):
            b = (a[0] + di, a[1] + dj)
            if b in rem:
                tot += rec(rem - {a, b})
        memo[rem] = tot
        return tot

    return rec(hs)


def hole_fillings(holes):
    """All domino tilings of `holes` as frozensets of domino-frozensets."""
    hs = frozenset(holes)
    out = []

    def rec(rem, cur):
        if not rem:
            out.append(frozenset(cur))
            return
        a = min(rem)
        for di, dj in ((1, 0), (0, 1)):
            b = (a[0] + di, a[1] + dj)
            if b in rem:
                rec(rem - {a, b}, cur | {frozenset((a, b))})

    rec(hs, set())
    return out


def is_tiling(img, cs):
    occ = frozenset().union(*img) if img else frozenset()
    if len(occ) != 2 * len(img) or occ != cs:
        return False
    for d in img:
        (a, b) = sorted(d)
        if abs(a[0] - b[0]) + abs(a[1] - b[1]) != 1:
            return False
    return True


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    for n in range(1, maxn + 1):
        T = all_tilings(n)
        Cn1 = frozenset(cells2(n + 1))
        An1 = 2 ** ((n + 1) * (n + 2) // 2)
        expect = 2 ** (n + 1)
        all_imgs = []
        tcount_hist = {}
        bad_criterion = 0
        bad_geom = 0
        first_bad = None
        for t in T:
            doms = sorted(t, key=sorted)
            imgs = [img_of(d, swap_mv(d, n)) for d in doms]
            occ = frozenset().union(*imgs)
            geom_ok = (len(occ) == 2 * len(doms)) and (occ <= Cn1)
            if not geom_ok:
                bad_geom += 1
                if first_bad is None:
                    first_bad = ('geom', t, imgs)
                continue
            holes = Cn1 - occ
            nt = count_tilings(holes)
            tcount_hist[nt] = tcount_hist.get(nt, 0) + 1
            if nt != expect:
                bad_criterion += 1
                if first_bad is None:
                    first_bad = ('holes=%d' % nt, t, sorted(holes))
                continue
            base = frozenset(imgs)
            for f in hole_fillings(holes):
                all_imgs.append(base | f)
        uniq = len(set(all_imgs))
        valid = all(is_tiling(x, Cn1) for x in all_imgs) if all_imgs else False
        bij = (bad_geom == 0 and bad_criterion == 0 and uniq == An1 and valid)
        print('n=%d: tilings=%d geom_bad=%d criterion_bad=%d tcount_hist=%s '
              'uniq=%d A=%d valid=%s bij=%s'
              % (n, len(T), bad_geom, bad_criterion, sorted(tcount_hist.items()),
                 uniq, An1, valid, bij))
        if first_bad is not None:
            kind = first_bad[0]
            print('  first bad (%s):' % kind)
            if kind == 'geom':
                for d, im in zip(sorted(first_bad[1], key=sorted), first_bad[2]):
                    print('    %s -> %s' % (sorted(d), sorted(im)))
            else:
                print('    holes: %s' % sorted(first_bad[2]))


if __name__ == '__main__':
    main()
