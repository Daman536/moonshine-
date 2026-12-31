# -*- coding: utf-8 -*-
r"""
probe_eklp62: THE EKLP MECHANISM CANDIDATE — deterministic, complete.

Rule (n-dependent coloring c(i,j) = (i+j+n) % 2 == 0 -> black):
  1. Every domino slides PERPENDICULAR to its long axis (swap rule):
     H domino {(r,c),(r,c+1)}: black-left -> (+1,0), black-right -> (-1,0)
     V domino {(r,c),(r+1,c)}: black-top  -> (0,+1), black-bottom -> (0,-1)
  2. EXCEPTION — stuck block: a fully-tiled 2x2 block whose black cells lie on
     the MAIN diagonal (its two parallel dominoes mutually place-swap under
     rule 1) instead slides DIAGONALLY as a unit by
         delta = (sign(ci), sign(cj)),  centroid (ci,cj) = (r+0.5, c+0.5)
     (away from the diamond center).

Checks per tiling of AD(n), n = 1..maxn:
  - images collision-free and inside AD(n+1)
  - holes = exactly n+1 disjoint 2x2 blocks, unique exact cover
  - fillings (2 each) collected; global bijection with T(n+1)
Also reports: #stuck blocks per tiling, whether any image exits AD(n+1)
(classical "deletion" candidates), and failure diagnostics.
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


def swap_mv(d, n):
    blk = wht = None
    for c in d:
        if (c[0] + c[1] + n) % 2 == 0:
            blk = c
        else:
            wht = c
    return (wht[1] - blk[1], wht[0] - blk[0])


def image(d, mv):
    return frozenset((a[0] + mv[0], a[1] + mv[1]) for a in d)


def shuffle_images(t, n, Cn1):
    """Returns (status, info). status in {'ok','oob','collision','holes'}.
    info: (doms, stuck_pairs, deltas, imgs, hole_blocks) on ok."""
    doms = sorted(t, key=sorted)
    k = len(doms)
    base = [swap_mv(d, n) for d in doms]
    imgs = [image(d, m) for d, m in zip(doms, base)]
    # stuck pairs: mutual place-swap
    stuck = []
    for i in range(k):
        for j in range(i + 1, k):
            if imgs[i] == frozenset(doms[j]) and imgs[j] == frozenset(doms[i]):
                stuck.append((i, j))
    deltas = {}
    for (i, j) in stuck:
        blk = frozenset(doms[i]) | frozenset(doms[j])
        bs = sorted(blk)
        ci = (bs[0][0] + bs[3][0]) / 2.0
        cj = (bs[0][1] + bs[3][1]) / 2.0
        deltas[(i, j)] = (1 if ci > 0 else -1, 1 if cj > 0 else -1)
    imgs2 = []
    stuck_set = set()
    for (i, j) in stuck:
        stuck_set.add(i)
        stuck_set.add(j)
    for i in range(k):
        if i in stuck_set:
            continue
        imgs2.append((i, imgs[i]))
    for (i, j), dl in deltas.items():
        imgs2.append((i, image(doms[i], dl)))
        imgs2.append((j, image(doms[j], dl)))
    occ = frozenset().union(*[im for _, im in imgs2]) if imgs2 else frozenset()
    if len(occ) != 2 * k:
        coll = [p for p in imgs2 if True]
        return ('collision', (doms, stuck, deltas, None, None))
    if not occ <= Cn1:
        oob = sorted(occ - Cn1)
        return ('oob', (doms, stuck, deltas, oob, None))
    holes = Cn1 - occ
    sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    if len(sols) != 1:
        return ('holes', (doms, stuck, deltas, None, holes))
    return ('ok', (doms, stuck, deltas, imgs2, sols[0]))


def fillings(blocks):
    per = []
    for b in blocks:
        bs = sorted(b)
        (i, j) = bs[0]
        per.append([(frozenset(((i, j), (i, j + 1))), frozenset(((i + 1, j), (i + 1, j + 1)))),
                    (frozenset(((i, j), (i + 1, j))), frozenset(((i, j + 1), (i + 1, j + 1))))])
    out = [frozenset()]
    for opts in per:
        out = [frozenset(list(s) + list(pair)) for s in out for pair in opts]
    return out


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    Tn1_cache = {}
    for n in range(1, maxn + 1):
        Tn = all_tilings(n)
        if n + 1 not in Tn1_cache:
            Tn1_cache[n + 1] = all_tilings(n + 1)
        Tn1 = Tn1_cache[n + 1]
        Cn1 = frozenset(cells2(n + 1))
        n_ok = 0
        stuck_hist = {}
        all_imgs = []
        fails = {'oob': 0, 'collision': 0, 'holes': 0}
        fail_details = []
        for t in Tn:
            status, info = shuffle_images(t, n, Cn1)
            if status != 'ok':
                fails[status] += 1
                if len(fail_details) < 6:
                    fail_details.append((status, info))
                continue
            n_ok += 1
            doms, stuck, deltas, imgs2, blocks = info
            stuck_hist[len(stuck)] = stuck_hist.get(len(stuck), 0) + 1
            kept = [im for _, im in imgs2]
            for f in fillings(blocks):
                all_imgs.append(frozenset(list(kept) + list(f)))
        total = len(all_imgs)
        uniq = len(set(all_imgs))
        bijective = (uniq == len(Tn1) and set(all_imgs) == set(Tn1))
        print(u"=== n=%d: ok=%d/%d stuck_hist=%s fails=%s fill=%d uniq=%d bij=%s" % (
            n, n_ok, len(Tn), sorted(stuck_hist.items()), fails, total, uniq, bijective))
        for (status, info) in fail_details:
            doms, stuck, deltas, extra, holes = info
            print(u"  [%s] doms=%s" % (status, [sorted(d) for d in doms]))
            print(u"     stuck=%s deltas=%s" % (stuck, deltas))
            if status == 'oob':
                print(u"     oob cells=%s" % (extra,))
            elif status == 'holes' and holes is not None:
                print(u"     holes=%s" % (sorted(holes),))


if __name__ == "__main__":
    main()
