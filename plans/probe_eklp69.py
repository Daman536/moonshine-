# -*- coding: utf-8 -*-
r"""
probe_eklp69: PASS-THROUGH rule for stuck pairs.

Base: perpendicular swap slide (verified bijective n<=3).
Stuck pair = two dominoes that mutually place-swap (img(D)==cells(E) and
img(E)==cells(D)) = a fully-tiled 2x2 block with main-diagonal black cells.
Under the swap rule the pair's images coincide with the pair itself, so the
image tiling equals the source tiling, holes = outer ring (no 2x2 blocks) -> fail.

NEW HYPOTHESIS (particle view): stuck dominoes PASS THROUGH each other:
each continues along its swap direction, moving 2x its swap vector.
  mv(D) = 2 * swap_mv(D)   for stuck dominoes; 1 * swap_mv otherwise.
Deterministic, position-independent. Never tested before (free-move probes
only allowed unit steps +/-1).

Bijection criterion (no T(n+1) enumeration):
  images distinct, count == A(n+1) = 2^((n+1)(n+2)/2), each image a valid
  tiling of AD(n+1)  =>  bijection onto T(n+1).
Hole structure required: holes = exactly n+1 disjoint 2x2 blocks (unique cover).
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


def shuffle_tiling(t, n, Cn1, mult):
    """mult: multiplier for stuck dominoes' swap vector (2 = pass-through).
    Return (status, moved_frozenset, blocks, nstuck)."""
    doms = sorted(t, key=sorted)
    k = len(doms)
    mvs = [swap_mv(d, n) for d in doms]
    imgs = [img_of(d, m) for d, m in zip(doms, mvs)]
    stuck = set()
    for i in range(k):
        for j in range(i + 1, k):
            if imgs[i] == doms[j] and imgs[j] == doms[i]:
                stuck.add(i)
                stuck.add(j)
    final = [img_of(d, (m[0] * mult, m[1] * mult) if idx in stuck else m)
             for idx, (d, m) in enumerate(zip(doms, mvs))]
    occ = frozenset().union(*final) if final else frozenset()
    if len(occ) != 2 * k:
        return ('collision', None, None, len(stuck))
    if not occ <= Cn1:
        return ('oob', None, None, len(stuck))
    holes = Cn1 - occ
    covs = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    if len(covs) != 1:
        return ('holes:%d' % len(covs), None, None, len(stuck))
    return ('ok', frozenset(final), covs[0], len(stuck))


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    mult = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    print(u"pass-through multiplier = %d" % mult)
    for n in range(1, maxn + 1):
        T = all_tilings(n)
        Cn1 = frozenset(cells2(n + 1))
        An1 = 2 ** ((n + 1) * (n + 2) // 2)
        all_imgs = []
        fails = {}
        nstuck_tot = 0
        okall = True
        for t in T:
            status, moved, blocks, ns = shuffle_tiling(t, n, Cn1, mult)
            nstuck_tot += ns
            if status != 'ok':
                fails[status] = fails.get(status, 0) + 1
                okall = False
                break
            for f in fillings(blocks):
                all_imgs.append(moved | f)
        if not okall:
            print(u"n=%d: FAIL %s" % (n, sorted(fails.items())))
            continue
        uniq = len(set(all_imgs))
        valid = all(is_tiling(im, Cn1) for im in all_imgs)
        bij = (uniq == An1 and valid)
        print(u"n=%d: tilings=%d uniq=%d A(n+1)=%d valid=%s bij=%s stuck_total=%d"
              % (n, len(T), uniq, An1, valid, bij, nstuck_tot))
        if not bij:
            # diagnose first duplicate
            seen = {}
            for im in all_imgs:
                if im in seen:
                    print(u"  first duplicate found")
                    break
                seen[im] = 1
            bad = [im for im in all_imgs if not is_tiling(im, Cn1)]
            print(u"  invalid images: %d" % len(bad))
            if bad:
                im = bad[0]
                occ = frozenset().union(*im)
                holes = Cn1 - occ
                print(u"  sample invalid: |img|=%d holes=%d" % (len(im), len(holes)))
            return
    print(u"ALL STAGES PASS")


if __name__ == "__main__":
    main()
