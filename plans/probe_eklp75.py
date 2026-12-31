# -*- coding: utf-8 -*-
r"""
probe_eklp75: cascade + DELETE outward-pointing dominoes (classical EKLP).

probe_eklp74: push/swap cascade fails at n=4 on exactly ONE tiling ('oob'):
a pushed domino lands outside AD(n+1). Classical EKLP answer: DELETE
dominoes whose image exits the (n+1)-diamond.

Arithmetic check: deleting d dominoes frees 2d cells; holes =
2(n+1)+2d cells = (n+1+d)/2 blocks; each block gives 2 fillings.
Global bijection requires total image count = A(n+1) = 2^(n+1) A(n),
which forces d constant across all tilings. Classical EKLP: d = n+1.

Rule (mode push / swap):
  1. swap mvs everywhere; stuck pairs -> afc delta.
  2. cascade: invaded dominoes pushed (mode push) or swap-then-push
     (mode swap), iterating to fixpoint.
  3. delete dominoes whose final image is not inside AD(n+1)
     (repeat cascade/delete until stable).
  4. holes must have a UNIQUE 2x2-block exact cover (any block count).
  5. global: images distinct, count = A(n+1), each a valid AD(n+1) tiling.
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
        out = [frozenset(list(s) + list(pair)) for s in out for pair in o]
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


def afc_delta(doms, i, j):
    blk = doms[i] | doms[j]
    bs = sorted(blk)
    ci = (bs[0][0] + bs[3][0]) / 2.0
    cj = (bs[0][1] + bs[3][1]) / 2.0
    return (1 if ci > 0 else -1, 1 if cj > 0 else -1)


def cascade_delete(t, n, Cn1, mode, maxiter=200):
    """Cascade with deletion of out-of-diamond images.
    Return (status, kept_imgs_frozenset, blocks, ndel, steps)."""
    doms = sorted(t, key=sorted)
    mvs = {}
    imgs = {}
    for idx, d in enumerate(doms):
        mvs[idx] = swap_mv(d, n)
        imgs[idx] = img_of(d, mvs[idx])
    k = len(doms)
    stuck = []
    for i in range(k):
        for j in range(i + 1, k):
            if imgs[i] == frozenset(doms[j]) and imgs[j] == frozenset(doms[i]):
                stuck.append((i, j))
    for (i, j) in stuck:
        dl = afc_delta(doms, i, j)
        mvs[i] = dl
        mvs[j] = dl
        imgs[i] = img_of(doms[i], dl)
        imgs[j] = img_of(doms[j], dl)
    moved = set(x for p in stuck for x in p)
    ndel = 0
    steps = 0
    alive = set(range(k))
    while steps < maxiter:
        steps += 1
        # 1. delete dominoes whose image exits AD(n+1)
        doomed = [i for i in alive if not imgs[i] <= Cn1]
        if doomed:
            for i in doomed:
                alive.discard(i)
                ndel += 1
            continue
        # 2. find a collision between a moved and any domino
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
        dl = mvs[i]
        if mode == 'swap' and j not in moved:
            trial = img_of(doms[j], swap_mv(doms[j], n))
            if not any(trial & imgs[x] for x in alive if x != j):
                mvs[j] = swap_mv(doms[j], n)
                imgs[j] = trial
                moved.add(j)
                continue
        mvs[j] = dl
        imgs[j] = img_of(doms[j], dl)
        moved.add(j)
    else:
        return ('maxiter', None, None, ndel, steps)
    kept = [imgs[i] for i in alive]
    occ = frozenset().union(*kept) if kept else frozenset()
    if len(occ) != 2 * len(kept):
        return ('collision', None, None, ndel, steps)
    holes = Cn1 - occ
    sols = exact_cover_2x2(holes)
    if len(sols) != 1:
        return ('holes:%d' % len(sols), None, None, ndel, steps)
    return ('ok', frozenset(kept), sols[0], ndel, steps)


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    for mode in ('push', 'swap'):
        print(u"===== mode=%s" % mode)
        for n in range(1, maxn + 1):
            T = all_tilings(n)
            Cn1 = frozenset(cells2(n + 1))
            An1 = 2 ** ((n + 1) * (n + 2) // 2)
            all_imgs = []
            fails = {}
            ndel_hist = {}
            okall = True
            for t in T:
                status, moved, blocks, nd, st = cascade_delete(t, n, Cn1, mode)
                ndel_hist[nd] = ndel_hist.get(nd, 0) + 1
                if status != 'ok':
                    fails[status] = fails.get(status, 0) + 1
                    okall = False
                    break
                for f in fillings(blocks):
                    all_imgs.append(moved | f)
            if not okall:
                print(u"n=%d: FAIL %s ndel_hist=%s"
                      % (n, sorted(fails.items()), sorted(ndel_hist.items())))
                continue
            uniq = len(set(all_imgs))
            valid = all(is_tiling(im, Cn1) for im in all_imgs)
            bij = (uniq == An1 and valid)
            print(u"n=%d: fill=%d uniq=%d A=%d valid=%s bij=%s ndel_hist=%s"
                  % (n, len(all_imgs), uniq, An1, valid, bij,
                     sorted(ndel_hist.items())))
            if not bij:
                return


if __name__ == "__main__":
    main()
