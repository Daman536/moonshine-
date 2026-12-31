# -*- coding: utf-8 -*-
r"""
probe_eklp66: dissect the n=4 failures of swap+stuck-diagonal.

Part A: over all T(4), classify base-swap collision structure:
  - mutual place-swaps (stuck pairs): img(D)==cells(E) AND img(E)==cells(D)
  - one-way place-swaps: img(D)==cells(E) but not mutual
  - partial hits: img(D) intersects cells(E) without equality
  Cross-tab with success of the away-from-center stuck fix (probe_eklp62 rule).

Part B: re-find the probe_eklp63-unfixable tilings (stuck dominoes free,
  9 unit moves each, others fixed at swap; no valid assignment).

Part C: for each unfixable tiling, search 3-deviation fixes:
  stuck dominoes free + ONE extra domino free (9 moves each).
  Report: extra domino's swap move vs fix move relative to the stuck
  block's away-from-center delta (push-rule signature).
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


MOVES9 = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1)]


def structure(t, n):
    doms = sorted(t, key=sorted)
    imgs = [img_of(d, swap_mv(d, n)) for d in doms]
    mutual = []
    oneway = []
    hits = []
    k = len(doms)
    for i in range(k):
        for j in range(i + 1, k):
            a = (imgs[i] == doms[j])
            b = (imgs[j] == doms[i])
            if a and b:
                mutual.append((i, j))
            elif a or b:
                oneway.append((i, j))
    for i in range(k):
        for j in range(k):
            if i != j and (imgs[i] & doms[j]) and imgs[i] != doms[j]:
                hits.append((i, j))
    return doms, imgs, mutual, oneway, hits


def afc_delta(doms, i, j):
    blk = doms[i] | doms[j]
    bs = sorted(blk)
    ci = (bs[0][0] + bs[3][0]) / 2.0
    cj = (bs[0][1] + bs[3][1]) / 2.0
    return (1 if ci > 0 else -1, 1 if cj > 0 else -1)


def afc_valid(t, n, Cn1):
    """probe_eklp62 rule: swap base, stuck blocks slide by afc delta."""
    doms, imgs, mutual, oneway, hits = structure(t, n)
    if oneway or hits:
        return False, 'base-collision'
    final = list(imgs)
    for (i, j) in mutual:
        dl = afc_delta(doms, i, j)
        final[i] = img_of(doms[i], dl)
        final[j] = img_of(doms[j], dl)
    seen = set()
    for im in final:
        if im & seen:
            return False, 'slide-collision'
        seen |= im
    if len(seen) != 2 * len(doms) or not seen <= Cn1:
        return False, 'oob'
    holes = Cn1 - seen
    covs = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    if len(covs) != 1:
        return False, 'holes:%d' % len(covs)
    return True, 'ok'


def _backtrack(doms, imgs, free, Cn1, n, cap):
    """Pruned DFS: dominoes in index order; free ones choose from MOVES9,
    others fixed at swap image. Prune on cell collision / OOB.
    Return up to cap solutions as move dicts."""
    k = len(doms)
    freeset = set(free)
    sols = []

    def rec(idx, occ, assign):
        if len(sols) >= cap:
            return
        if idx == k:
            holes = Cn1 - occ
            covs = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
            if len(covs) == 1:
                sols.append(dict(assign))
            return
        choices = MOVES9 if idx in freeset else [None]
        for mv in choices:
            im = imgs[idx] if mv is None else img_of(doms[idx], mv)
            if im & occ or not im <= Cn1:
                continue
            assign[idx] = mv
            rec(idx + 1, occ | im, assign)
            del assign[idx]

    rec(0, frozenset(), {})
    return sols


def stuck_free_search(t, n, Cn1):
    """Stuck dominoes free (9 moves each), others at swap. Return solutions
    (list of move dicts) or [] if none."""
    doms, imgs, mutual, oneway, hits = structure(t, n)
    stuckset = set()
    for (i, j) in mutual:
        stuckset.add(i)
        stuckset.add(j)
    return _backtrack(doms, imgs, sorted(stuckset), Cn1, n, cap=200)


def dev_search(t, n, Cn1, extra_pool):
    """Stuck dominoes free + one extra domino from extra_pool free.
    Return list of (extra_idx, extra_move, stuck_assign)."""
    doms, imgs, mutual, oneway, hits = structure(t, n)
    stuckset = set()
    for (i, j) in mutual:
        stuckset.add(i)
        stuckset.add(j)
    out = []
    for e in extra_pool:
        if e in stuckset:
            continue
        sols = _backtrack(doms, imgs, sorted(stuckset | {e}), Cn1, n, cap=200)
        for a in sols:
            out.append((e, a[e], a))
    return out


def dstr(mv):
    return u"(%+d,%+d)" % mv


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    T = all_tilings(n)
    Cn1 = frozenset(cells2(n + 1))
    print(u"=== Part A: structure of %d tilings at n=%d" % (len(T), n))
    stats = {}
    unfixable = []
    for t in T:
        doms, imgs, mutual, oneway, hits = structure(t, n)
        ok, why = afc_valid(t, n, Cn1)
        sols = stuck_free_search(t, n, Cn1)
        key = (len(mutual), bool(oneway), bool(hits), ok, bool(sols))
        stats[key] = stats.get(key, 0) + 1
        if not sols:
            unfixable.append(t)
    print(u"  (n_mutual, oneway, hits, afc_ok, stuckfix_ok) -> count")
    for key in sorted(stats):
        print(u"  %s -> %d" % (key, stats[key]))
    print(u"  unfixable (stuck-free search): %d" % len(unfixable))

    print(u"=== Part B/C: unfixable tilings detail + 3-dev search")
    for t in unfixable:
        doms, imgs, mutual, oneway, hits = structure(t, n)
        print(u"--- tiling with %d stuck pairs, oneway=%d, hits=%d"
              % (len(mutual), len(oneway), len(hits)))
        for (i, j) in mutual:
            dl = afc_delta(doms, i, j)
            print(u"  stuck (%d,%d): doms %s / %s, afc delta %s"
                  % (i, j, sorted(doms[i]), sorted(doms[j]), dstr(dl)))
        for (i, j) in oneway:
            print(u"  oneway: img(%d)=%s == doms(%d)=%s"
                  % (i, sorted(imgs[i]), j, sorted(doms[j])))
        for (i, j) in hits[:12]:
            print(u"  hit: img(%d)=%s hits doms(%d)=%s"
                  % (i, sorted(imgs[i]), j, sorted(doms[j])))
        others = [i for i in range(len(doms))
                  if i not in set(x for p in mutual for x in p)]
        sols = dev_search(t, n, Cn1, others)
        print(u"  3-dev solutions: %d" % len(sols))
        seen_sig = set()
        for (e, em, assign) in sols[:40]:
            doms_e = sorted(doms[e])
            mv_e = swap_mv(doms[e], n)
            sig = (e, em)
            if sig in seen_sig:
                continue
            seen_sig.add(sig)
            print(u"    extra domino %d %s: swap mv %s -> fix mv %s"
                  % (e, doms_e, dstr(mv_e), dstr(em)))
        if len(seen_sig) > 0 and len(sols) > 40:
            print(u"    ... (%d more)" % (len(sols) - 40))


if __name__ == "__main__":
    main()
