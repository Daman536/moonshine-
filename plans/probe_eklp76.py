# -*- coding: utf-8 -*-
r"""
probe_eklp76: dissect the single failing tiling of probe_eklp75 (n=4,
mode push/swap, cascade+delete). Dump:
  - tiling dominoes, stuck pairs, afc deltas
  - cascade trace: every conflict + action taken
  - the domino whose image exits AD(5): cells, exit vector
  - after deletion: holes, why not block-coverable
  - for the deleted domino: all 9 moves, which are collision-free+inside,
    and which of those make the hole structure block-coverable
  - also: what if we additionally delete a neighbor domino?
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


def afc_delta(doms, i, j):
    blk = doms[i] | doms[j]
    bs = sorted(blk)
    ci = (bs[0][0] + bs[3][0]) / 2.0
    cj = (bs[0][1] + bs[3][1]) / 2.0
    return (1 if ci > 0 else -1, 1 if cj > 0 else -1)


MOVES9 = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1)]


def cascade_trace(t, n, Cn1, mode, verbose=True, maxiter=200):
    doms = sorted(t, key=sorted)
    k = len(doms)
    mvs = {}
    imgs = {}
    for idx, d in enumerate(doms):
        mvs[idx] = swap_mv(d, n)
        imgs[idx] = img_of(d, mvs[idx])
    stuck = []
    for i in range(k):
        for j in range(i + 1, k):
            if imgs[i] == frozenset(doms[j]) and imgs[j] == frozenset(doms[i]):
                stuck.append((i, j))
    if verbose:
        print(u"  k=%d stuck=%s" % (k, stuck))
    for (i, j) in stuck:
        dl = afc_delta(doms, i, j)
        mvs[i] = dl
        mvs[j] = dl
        imgs[i] = img_of(doms[i], dl)
        imgs[j] = img_of(doms[j], dl)
        if verbose:
            print(u"  stuck (%d,%d) delta=%s doms %s | %s"
                  % (i, j, dl, sorted(doms[i]), sorted(doms[j])))
    moved = set(x for p in stuck for x in p)
    alive = set(range(k))
    steps = 0
    while steps < maxiter:
        steps += 1
        doomed = [i for i in sorted(alive) if not imgs[i] <= Cn1]
        if doomed:
            for i in doomed:
                if verbose:
                    print(u"  DELETE domino %d %s (img %s oob cells %s)"
                          % (i, sorted(doms[i]), sorted(imgs[i]),
                             sorted(imgs[i] - Cn1)))
                alive.discard(i)
            continue
        conflict = None
        for i in sorted(alive):
            if i not in moved:
                continue
            for j in sorted(alive):
                if j == i:
                    continue
                if imgs[i] & imgs[j]:
                    conflict = (i, j)
                    break
            if conflict:
                break
        if conflict is None:
            break
        (i, j) = conflict
        if verbose:
            print(u"  conflict: moved %d img %s  vs  %d (img %s)"
                  % (i, sorted(imgs[i]), j, sorted(imgs[j])))
        dl = mvs[i]
        if mode == 'swap' and j not in moved:
            trial = img_of(doms[j], swap_mv(doms[j], n))
            if not any(trial & imgs[x] for x in alive if x != j):
                mvs[j] = swap_mv(doms[j], n)
                imgs[j] = trial
                moved.add(j)
                if verbose:
                    print(u"    -> %d takes own swap mv" % j)
                continue
        mvs[j] = dl
        imgs[j] = img_of(doms[j], dl)
        moved.add(j)
        if verbose:
            print(u"    -> push %d by %s" % (j, dl))
    kept = [imgs[i] for i in sorted(alive)]
    occ = frozenset().union(*kept) if kept else frozenset()
    holes = Cn1 - occ
    sols = exact_cover_2x2(holes)
    if verbose:
        print(u"  final: kept=%d holes=%d covers=%d" % (len(kept), len(holes), len(sols)))
        print(u"  holes: %s" % sorted(holes))
    return doms, imgs, alive, holes, sols


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    mode = sys.argv[2] if len(sys.argv) > 2 else 'swap'
    T = all_tilings(n)
    Cn1 = frozenset(cells2(n + 1))
    bad = []
    for t in T:
        doms, imgs, alive, holes, sols = cascade_trace(t, n, Cn1, mode, verbose=False)
        if len(sols) != 1:
            bad.append(t)
    print(u"n=%d mode=%s: bad tilings=%d" % (n, mode, len(bad)))
    for t in bad[:3]:
        print(u"=== bad tiling")
        doms, imgs, alive, holes, sols = cascade_trace(t, n, Cn1, mode, verbose=True)
        # for each deleted domino, try all 9 moves
        deleted = [i for i in range(len(doms)) if i not in alive]
        for i in deleted:
            print(u"  domino %d %s candidates:" % (i, sorted(doms[i])))
            for mv in MOVES9:
                im = img_of(doms[i], mv)
                if not im <= Cn1:
                    continue
                occ2 = occ | im
                h2 = Cn1 - occ2
                s2 = exact_cover_2x2(h2)
                print(u"    mv=%s img=%s holes=%d covers=%d%s"
                      % (mv, sorted(im), len(h2), len(s2),
                         u"  <-- FIX" if len(s2) == 1 else u""))
        # also: what if the last pushed domino (source of conflict) used
        # another move? list all 9 for every alive domino that could fix
        for i in sorted(alive):
            fixes = []
            for mv in MOVES9:
                im = img_of(doms[i], mv)
                occ2 = (occ - imgs[i]) | im
                if len(occ2) != len(occ):
                    continue
                if not occ2 <= Cn1:
                    continue
                h2 = Cn1 - occ2
                s2 = exact_cover_2x2(h2)
                if len(s2) == 1:
                    fixes.append((mv, sorted(im)))
            if fixes:
                print(u"  single-change fix for domino %d %s (current img %s): %s"
                      % (i, sorted(doms[i]), sorted(imgs[i]), fixes))


if __name__ == "__main__":
    main()
