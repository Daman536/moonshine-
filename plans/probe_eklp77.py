# -*- coding: utf-8 -*-
r"""
probe_eklp77: pass-through continuation chains.

Established facts:
  - perpendicular swap field works n<=3 (bijection), stuck pairs need the
    afc diagonal exception (probe_eklp62: bij n=1,2,3).
  - n=4: 48 tilings fail: the afc-slid stuck block lands on a neighbor's
    swap image (probe_eklp62/66).
  - stuck-only freedom cannot fix 4 of them (probe_eklp63) -> non-stuck
    dominoes MUST deviate.
  - pushing invaded dominoes by the block's delta breaks the hole
    structure (probe_eklp75/76: holes not 4-divisible, oob exits).
  - deletion cannot occur in a bijective shuffle (holes must be exactly
    4(n+1) cells = n+1 blocks, so all k dominoes must remain).

RULE X (particle continuation):
  1. every domino has velocity = swap mv; stuck pairs move as a unit by
     the afc diagonal delta (right of way).
  2. while some two images overlap: pick a colliding pair; the domino
     that is NOT the stuck-exception mover (if any) CONTINUES: moves by
     2x its own velocity (pass-through). If both are exception movers or
     both already continued -> fail this tiling.
  3. success requires: all images inside AD(n+1), pairwise disjoint,
     holes = unique cover by exactly n+1 2x2 blocks.
  4. global: over all tilings, images distinct and count = A(n+1),
     each a valid tiling -> bijection.

Also traces the first failing tiling in detail.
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


def rule_x(t, n, Cn1, verbose=False, maxsteps=100):
    """RULE X. Return (status, imgs dict, ncont, blocks)."""
    doms = sorted(t, key=sorted)
    k = len(doms)
    vel = [swap_mv(d, n) for d in doms]
    imgs = [img_of(d, m) for d, m in zip(doms, vel)]
    exception = set()   # indices moving by afc (stuck pair members)
    for i in range(k):
        for j in range(i + 1, k):
            if imgs[i] == frozenset(doms[j]) and imgs[j] == frozenset(doms[i]):
                dl = afc_delta(doms, i, j)
                vel[i] = dl
                vel[j] = dl
                imgs[i] = img_of(doms[i], dl)
                imgs[j] = img_of(doms[j], dl)
                exception.add(i)
                exception.add(j)
    cont = set()        # indices that already continued (2x)
    steps = 0
    while steps < maxsteps:
        steps += 1
        conflict = None
        for i in range(k):
            for j in range(i + 1, k):
                if imgs[i] & imgs[j]:
                    conflict = (i, j)
                    break
            if conflict:
                break
        if conflict is None:
            break
        (i, j) = conflict
        if verbose:
            print(u"    conflict %d img %s vs %d img %s"
                  % (i, sorted(imgs[i]), j, sorted(imgs[j])))
        # choose who continues: prefer non-exception, not-yet-continued
        cands = [x for x in (i, j)
                 if x not in exception and x not in cont]
        if not cands:
            if verbose:
                print(u"    -> both frozen, FAIL")
            return ('frozen', None, steps, None)
        x = cands[0]
        v = vel[x]
        vel[x] = (2 * v[0], 2 * v[1])
        imgs[x] = img_of(doms[x], vel[x])
        cont.add(x)
        if verbose:
            print(u"    -> %d continues to %s (img %s)"
                  % (x, vel[x], sorted(imgs[x])))
    else:
        return ('maxiter', None, steps, None)
    occ = frozenset().union(*imgs) if imgs else frozenset()
    if len(occ) != 2 * k:
        return ('collision', None, steps, None)
    if not occ <= Cn1:
        return ('oob', None, steps, None)
    holes = Cn1 - occ
    covs = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    if len(covs) != 1:
        return ('holes:%d' % len(covs), None, steps, None)
    return ('ok', imgs, steps, covs[0])


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    for n in range(1, maxn + 1):
        T = all_tilings(n)
        Cn1 = frozenset(cells2(n + 1))
        An1 = 2 ** ((n + 1) * (n + 2) // 2)
        all_imgs = []
        fails = {}
        cont_hist = {}
        okall = True
        first_fail = None
        for t in T:
            status, imgs, st, blocks = rule_x(t, n, Cn1)
            cont_hist[st] = cont_hist.get(st, 0) + 1
            if status != 'ok':
                fails[status] = fails.get(status, 0) + 1
                if first_fail is None:
                    first_fail = (t, status)
                okall = False
                break
            moved = frozenset(imgs)
            for f in fillings(blocks):
                all_imgs.append(moved | f)
        if not okall:
            print(u"n=%d: FAIL %s steps_hist=%s"
                  % (n, sorted(fails.items()), sorted(cont_hist.items())))
            if first_fail:
                print(u"  --- trace of first failing tiling (%s):"
                      % first_fail[1])
                rule_x(first_fail[0], n, Cn1, verbose=True)
            return
        uniq = len(set(all_imgs))
        valid = all(is_tiling(im, Cn1) for im in all_imgs)
        bij = (uniq == An1 and valid)
        print(u"n=%d: fill=%d uniq=%d A=%d valid=%s bij=%s steps_hist=%s"
              % (n, len(all_imgs), uniq, An1, valid, bij,
                 sorted(cont_hist.items())))
        if not bij:
            return
    print(u"ALL STAGES PASS")


if __name__ == "__main__":
    main()
