# -*- coding: utf-8 -*-
r"""
probe_eklp74: cascade rules for the swap+stuck mechanism.

Background: probe_eklp73 proved the stuck-delta-only rule dead (48 n=4
tilings need ('V',-1,-1) deltas outside the n=3-narrowed set; 2 tilings
unfixable even with 1 extra free domino). Hypothesis: CASCADES.

Rule P (push): 
  1. all dominoes at swap mv.
  2. stuck pairs: block slides by afc delta (sign ci, sign cj).
  3. while some image collides: every domino whose CURRENT image overlaps
     an already-slid block's image is PUSHED by that block's delta.
  Iterate to fixpoint (or fail).
Rule S (swap-in-place fallback):
  same, but a pushed domino instead performs its own swap mv if free.
Both deterministic. Test n=1..4: validity + global bijection (count/uniq).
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


def cascade(t, n, Cn1, mode, maxiter=50):
    """mode 'push': invaded dominoes pushed by same delta.
       mode 'swap': invaded dominoes try own swap mv; if still colliding,
                    pushed by same delta.
    Return (status, imgs, nsteps, pushed_count)."""
    doms = sorted(t, key=sorted)
    k = len(doms)
    mvs = [swap_mv(d, n) for d in doms]
    imgs = [img_of(d, m) for d, m in zip(doms, mvs)]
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
    npushed = 0
    steps = 0
    while steps < maxiter:
        steps += 1
        # find first colliding pair (slid vs anything)
        conflict = None
        for i in range(k):
            if i not in moved:
                continue
            for j in range(k):
                if j == i or j in moved:
                    continue
                if imgs[i] & imgs[j]:
                    conflict = (i, j)
                    break
            if conflict:
                break
        if conflict is None:
            # also check slid-vs-slid
            for i in range(k):
                if i not in moved:
                    continue
                for j in range(i + 1, k):
                    if j in moved and (imgs[i] & imgs[j]):
                        conflict = (i, j)
                        break
                if conflict:
                    break
        if conflict is None:
            break
        (i, j) = conflict
        # push j by delta of the moving block i
        dl = mvs[i]
        if mode == 'swap' and j not in moved:
            trial = img_of(doms[j], swap_mv(doms[j], n))
            if not any(trial & imgs[x] for x in range(k) if x != j):
                mvs[j] = swap_mv(doms[j], n)
                imgs[j] = trial
                moved.add(j)
                npushed += 1
                continue
        mvs[j] = dl
        imgs[j] = img_of(doms[j], dl)
        moved.add(j)
        npushed += 1
    else:
        return ('maxiter', None, steps, npushed)
    occ = frozenset().union(*imgs) if imgs else frozenset()
    if len(occ) != 2 * k:
        return ('collision', None, steps, npushed)
    if not occ <= Cn1:
        return ('oob', None, steps, npushed)
    holes = Cn1 - occ
    covs = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    if len(covs) != 1:
        return ('holes:%d' % len(covs), None, steps, npushed)
    return ('ok', imgs, steps, npushed)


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
            steps_hist = {}
            pushed_tot = 0
            okall = True
            for t in T:
                status, imgs, st, np_ = cascade(t, n, Cn1, mode)
                steps_hist[st] = steps_hist.get(st, 0) + 1
                pushed_tot += np_
                if status != 'ok':
                    fails[status] = fails.get(status, 0) + 1
                    okall = False
                    break
                moved = frozenset(imgs)
                occ = frozenset().union(*imgs)
                holes = Cn1 - occ
                covs = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
                for f in fillings(covs[0]):
                    all_imgs.append(moved | f)
            if not okall:
                print(u"n=%d: FAIL %s steps_hist=%s"
                      % (n, sorted(fails.items()), sorted(steps_hist.items())))
                continue
            uniq = len(set(all_imgs))
            valid = all(is_tiling(im, Cn1) for im in all_imgs)
            bij = (uniq == An1 and valid)
            print(u"n=%d: fill=%d uniq=%d A=%d valid=%s bij=%s steps=%s pushed=%d"
                  % (n, len(all_imgs), uniq, An1, valid, bij,
                     sorted(steps_hist.items()), pushed_tot))
            if not bij:
                return


if __name__ == "__main__":
    main()
