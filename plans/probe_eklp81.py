# -*- coding: utf-8 -*-
r"""
probe_eklp81: brute-force the FOUR-QUADRANT coloring family (the real EKLP
setting) instead of the ordinary checkerboard.

Key insight from literature notes: EKLP's "bad domino" is defined via a
nonstandard four-quadrant partition of the diamond (ordinary checkerboard
=> no bad dominoes exist).  The four quadrant boundaries at cell centers
(2i+1, 2j+1) are the lines  i = j  and  i + j = -1  (i.e. 2i+1 = -(2j+1)).
So a general quadrant coloring is

    black(i,j) = ((i+j) % 2 == 0) XOR a*[i>j] XOR b*[i+j>=0]   (mod 2)

with tie-breaks t1 (cells with i==j) and t2 (cells with i+j==-1) assigning
boundary cells to one side:  2(a,b) x 2(t1) x 2(t2) = 16 colorings, all
n-independent (defined on the infinite lattice; AD(n) inherits).

Movement families (domino with white cell w, black cell b, db = b - w):
  M1  parallel toward black:      mv = db
  M2a perpendicular (rotate +):   mv = (db_j, -db_i)
  M2b perpendicular (rotate -):   mv = (-db_j, db_i)
  M3  quadrant direction of the black cell:
      quadrant (u,v) = ([i>j], [i+j>=0]) -> vec (0,1),(1,0),(0,-1),(-1,0)
      for (0,1),(1,1),(1,0),(0,0) respectively.

Deletion rule (SKILL.md doctrine): a domino is BAD (deleted) iff its moved
image is not a subset of AD(n) ("outward-pointing dominoes").

Verification per tiling of AD(n):
  1. delete bad dominoes; slide the rest by mv
  2. images pairwise disjoint and inside AD(n+1)
  3. uncovered U = AD(n+1) - images has EXACTLY 2^(n+1) domino tilings
  4. global: union of (slid dominoes + each filling of U) over all tilings
     is a bijection onto the tilings of AD(n+1).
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


def build_coloring(n, a, b, t1, t2):
    """Returns (blackset, qvec) for AD(n): blackset = frozenset of black
    cells; qvec maps cell -> quadrant movement vector (M3)."""
    black = set()
    qvec = {}
    for (i, j) in cells2(n):
        u = (i > j) if t1 else (i >= j)
        v = (i + j >= 0) if t2 else (i + j >= -1)
        base = ((i + j) % 2 == 0)
        if base ^ (a and u) ^ (b and v):
            black.add((i, j))
        qvec[(i, j)] = {(0, 1): (0, 1), (1, 1): (1, 0),
                        (1, 0): (0, -1), (0, 0): (-1, 0)}[(int(u), int(v))]
    return frozenset(black), qvec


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


def check_mechanism(n, black, qvec, mvfun, Cn, Cn1):
    """Run the delete+slide mechanism on all tilings of AD(n).
    Returns (fail_kind, first_fail_info, all_imgs, tcount_hist)."""
    An1 = 2 ** ((n + 1) * (n + 2) // 2)
    expect = 2 ** (n + 1)
    all_imgs = []
    tcount_hist = {}
    first_fail = None
    for t in all_tilings(n):
        good = []
        bad_cells = set()
        ok = True
        for d in t:
            (p, q) = sorted(d)
            w, b = (p, q) if q in black else (q, p)
            if b not in black:
                ok = False  # domino not properly colored (shouldn't happen)
                break
            mv = mvfun(w, b, qvec)
            im = img_of(d, mv)
            if im <= Cn:
                good.append(im)
            else:
                bad_cells |= set(d)
        if not ok:
            return ('color', None, [], {})
        occ = frozenset().union(*good) if good else frozenset()
        if len(occ) != 2 * len(good) or not occ <= Cn1:
            if first_fail is None:
                first_fail = ('geom', t)
            continue
        U = Cn1 - occ
        nt = count_tilings(U)
        tcount_hist[nt] = tcount_hist.get(nt, 0) + 1
        if nt != expect:
            if first_fail is None:
                first_fail = ('holes=%d' % nt, t, sorted(U))
            continue
        base = frozenset(good)
        for f in hole_fillings(U):
            all_imgs.append(base | f)
    uniq = len(set(all_imgs))
    valid = all(is_tiling(x, Cn1) for x in all_imgs) if all_imgs else False
    if first_fail is not None:
        return ('fail', first_fail, all_imgs, tcount_hist)
    if uniq != An1 or not valid:
        return ('bij:%d' % uniq, None, all_imgs, tcount_hist)
    return ('ok', None, all_imgs, tcount_hist)


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    moves = {
        'M1': lambda w, b, qv: (b[0] - w[0], b[1] - w[1]),
        'M2a': lambda w, b, qv: (b[1] - w[1], -(b[0] - w[0])),
        'M2b': lambda w, b, qv: (-(b[1] - w[1]), b[0] - w[0]),
        'M3': lambda w, b, qv: qv[b],
    }
    survivors = []
    for (a, b_, t1, t2) in product((0, 1), repeat=4):
        for mname, mvfun in moves.items():
            ok_all = True
            report = []
            for n in range(1, maxn + 1):
                Cn = frozenset(cells2(n))
                Cn1 = frozenset(cells2(n + 1))
                black, qv = build_coloring(n, a, b_, t1, t2)
                status, ff, imgs, th = check_mechanism(n, black, qv, mvfun, Cn, Cn1)
                report.append('n=%d:%s' % (n, status if status != 'ok' else 'ok'))
                if status != 'ok':
                    ok_all = False
                    break
            tag = 'a=%d b=%d t1=%d t2=%d %s' % (a, b_, t1, t2, mname)
            if ok_all:
                print('SURVIVOR %s  %s' % (tag, ' '.join(report)))
                survivors.append(tag)
            else:
                print('dead      %s  %s' % (tag, ' '.join(report)))
    print('---- survivors: %d' % len(survivors))
    for s in survivors:
        print('  ' + s)


if __name__ == '__main__':
    main()
