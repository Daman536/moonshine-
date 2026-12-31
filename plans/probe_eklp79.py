# -*- coding: utf-8 -*-
r"""
probe_eklp79: dissect the n>=2 failure of the PURE perpendicular-swap rule.

Facts established so far:
  - n=1: pure swap (each domino moves perpendicular, in the direction of its
    black square) is bijective: 2 tilings -> 4 images each, holes = exactly
    2 disjoint 2x2 blocks.  No stuck pairs exist at n=1 (blacks are on the
    anti-diagonal of the unique 2x2 block -> the two dominoes move APART).
  - probe_eklp71: pure swap DEAD at n=2.
  - probe_eklp62/73: swap + deterministic stuck-pair delta tables DEAD
    (48 failures at n=4 / CSP infeasible).
  - probe_eklp74/75/76: push-cascades dead; deletion dead (parity).

This script dumps the exact geometry of every failing tiling under
  (A) pure swap, and
  (B) rule Z: stuck-pair members move perpendicular AWAY from each other
      (they separate, vacating the 2x2 block), everyone else pure swap,
for n = 1..maxn, so the correct resolution can be designed from data.
"""

import sys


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


def exact_cover_2x2(holes):
    hs = set(holes)
    blocks = []
    for (i, j) in holes:
        if (i + 1, j) in hs and (i, j + 1) in hs and (i + 1, j + 1) in hs:
            blocks.append(frozenset(((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1))))
    sols = []

    def rec(rem, chosen):
        if not rem:
            sols.append(tuple(sorted(chosen, key=sorted)))
            return
        c = min(rem)
        for b in blocks:
            if c in b and b <= rem:
                rec(rem - b, chosen | {b})

    rec(frozenset(hs), set())
    return sols


def fillings(blocks):
    per = []
    for b in blocks:
        bs = sorted(b)
        (r, c) = bs[0]
        per.append([(frozenset(((r, c), (r, c + 1))), frozenset(((r + 1, c), (r + 1, c + 1)))),
                    (frozenset(((r, c), (r + 1, c))), frozenset(((r, c + 1), (r + 1, c + 1))))])
    out = [frozenset()]
    for o in per:
        out = [frozenset(list(s) + list(p)) for s in out for p in o]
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


def rule_mvs(doms, n, mode):
    """mode 'swap': everyone moves perpendicular toward black.
    mode 'z': stuck-pair members (mutual place-swap under swap rule) move
    perpendicular AWAY from each other instead."""
    k = len(doms)
    mvs = [swap_mv(d, n) for d in doms]
    imgs0 = [img_of(d, m) for d, m in zip(doms, mvs)]
    stuck = []
    for i in range(k):
        for j in range(i + 1, k):
            if imgs0[i] == frozenset(doms[j]) and imgs0[j] == frozenset(doms[i]):
                stuck.append((i, j))
    if mode == 'z':
        for (i, j) in stuck:
            di = sorted(doms[i])
            dj = sorted(doms[j])
            if di[0][0] == di[1][0]:      # horizontal dominoes (stacked)
                top, bot = (i, j) if di[0][0] < dj[0][0] else (j, i)
                mvs[top] = (-1, 0)
                mvs[bot] = (1, 0)
            else:                          # vertical dominoes (side by side)
                left, right = (i, j) if di[0][1] < dj[0][1] else (j, i)
                mvs[left] = (0, -1)
                mvs[right] = (0, 1)
    return mvs, stuck


def analyze(doms, mvs, n, Cn1):
    imgs = [img_of(d, m) for d, m in zip(doms, mvs)]
    k = len(doms)
    coll = []
    for i in range(k):
        for j in range(i + 1, k):
            both = imgs[i] & imgs[j]
            if both:
                coll.append((i, j, tuple(sorted(both))))
    occ = frozenset().union(*imgs) if imgs else frozenset()
    oob = tuple(sorted(occ - Cn1))
    holes = Cn1 - occ
    covs = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    status = 'ok'
    if coll:
        status = 'collision'
    elif oob:
        status = 'oob'
    elif len(covs) != 1:
        status = 'holes:%d' % len(covs)
    return status, imgs, coll, oob, holes, covs


def dump(doms, mvs, imgs, coll, oob, holes, covs):
    print('    tiling:')
    for idx in range(len(doms)):
        print('      [%d] cells %-24s mv %-8s img %s'
              % (idx, sorted(doms[idx]), mvs[idx], sorted(imgs[idx])))
    if coll:
        print('    collisions:', coll)
    if oob:
        print('    oob cells:', oob)
    print('    holes (%d): %s' % (len(holes), sorted(holes)))
    print('    good covers (%d): %s' % (len(covs), [sorted(b) for b in covs]))


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    dump_max_n = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    for n in range(1, maxn + 1):
        T = all_tilings(n)
        Cn1 = frozenset(cells2(n + 1))
        An1 = 2 ** ((n + 1) * (n + 2) // 2)
        for mode in ('swap', 'z'):
            stats = {}
            stuck_hist = {}
            all_imgs = []
            first_fail = None
            nfail = 0
            for t in T:
                doms = sorted(t, key=sorted)
                mvs, stuck = rule_mvs(doms, n, mode)
                stuck_hist[len(stuck)] = stuck_hist.get(len(stuck), 0) + 1
                status, imgs, coll, oob, holes, covs = analyze(doms, mvs, n, Cn1)
                stats[status] = stats.get(status, 0) + 1
                if status == 'ok':
                    base = frozenset(imgs)
                    for f in fillings(covs[0]):
                        all_imgs.append(base | f)
                else:
                    nfail += 1
                    if first_fail is None:
                        first_fail = (doms, mvs, imgs, coll, oob, holes, covs)
                    if n <= dump_max_n:
                        print('  n=%d mode=%s FAILURE (%s):' % (n, mode, status))
                        dump(doms, mvs, imgs, coll, oob, holes, covs)
            uniq = len(set(all_imgs))
            valid = all(is_tiling(x, Cn1) for x in all_imgs) if all_imgs else False
            bij = (not nfail) and uniq == An1 and valid
            print('n=%d mode=%-4s: stats=%s stuck_hist=%s uniq=%d A=%d bij=%s'
                  % (n, mode, sorted(stats.items()), sorted(stuck_hist.items()),
                     uniq, An1, bij))
            if first_fail is not None and n > dump_max_n:
                print('  first failure (%s):' % 'see stats')
                dump(*first_fail)


if __name__ == '__main__':
    main()
