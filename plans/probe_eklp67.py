# -*- coding: utf-8 -*-
r"""
probe_eklp67: TRUE EKLP family - DIAGONAL slide for every domino.

SKILL.md: "delete outward-pointing dominoes, slide the remaining ones
diagonally outward, and fill the resulting gaps."

Rule space per domino:
  H domino {(r,c),(r,c+1)}, black cell b:
    perp component p = +1 if black west else -1   (swap-rule component)
    along component a = -1 if black west else +1  (toward black)
    mv = (sP*p, sA*a)          with sign multipliers sP, sA in {+1,-1}
  V domino {(r,c),(r+1,c)}, black cell b:
    perp q = +1 if black top else -1              (swap-rule component)
    along b2 = -1 if black top else +1            (toward black)
    mv = (sA2*b2, sP2*q)
  phase in {0,1}: black iff (i+j+n+phase)%2==0
  deletion: remove dominoes whose black cell lies on chosen boundary edges
    (N: no cell above in AD(n), etc.); 6 edge-set options.

Staged sweep n=1..maxn; bijection = distinct images, count A(n+1),
each image a valid tiling of AD(n+1).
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


EDGE_SETS = [('N', 'E'), ('S', 'W'), ('N', 'W'), ('S', 'E'),
             ('N', 'E', 'S', 'W'), ()]


def make_Ecache(maxn):
    Ecache = {}
    for n in range(1, maxn + 1):
        cs = set(cells2(n))
        Ecache[n] = {
            'N': frozenset(c for c in cs if (c[0] - 1, c[1]) not in cs),
            'S': frozenset(c for c in cs if (c[0] + 1, c[1]) not in cs),
            'E': frozenset(c for c in cs if (c[0], c[1] + 1) not in cs),
            'W': frozenset(c for c in cs if (c[0], c[1] - 1) not in cs),
        }
    return Ecache


def shuffle_tiling(t, n, Cn1, edgeset, phase, sPH, sAH, sPV, sAV, Ecache):
    """Diagonal slide. Return (status, moved_frozenset_of_dominos, blocks)."""
    doms = sorted(t, key=sorted)
    bset = set()
    for name in edgeset:
        bset |= Ecache[n][name]
    moved = []
    for d in doms:
        (a, b) = sorted(d)
        blk, wht = (a, b) if ((a[0] + a[1] + n + phase) % 2 == 0) else (b, a)
        if blk in bset:
            continue  # deleted
        horiz = (a[0] == b[0])
        if horiz:
            # black west -> p=+1 (swap: south), a=-1 (toward black, west)
            west = (blk[1] < wht[1])
            p = 1 if west else -1
            al = -1 if west else 1
            mv = (sPH * p, sAH * al)
        else:
            top = (blk[0] < wht[0])
            q = 1 if top else -1      # swap: black top -> east (+1 col)
            al = -1 if top else 1     # toward black: up (row -1)
            mv = (sAV * al, sPV * q)
        moved.append(frozenset((c[0] + mv[0], c[1] + mv[1]) for c in d))
    occ = frozenset().union(*moved) if moved else frozenset()
    if len(occ) != 2 * len(moved):
        return ('collision', None, None)
    if not occ <= Cn1:
        return ('oob', None, None)
    holes = Cn1 - occ
    covs = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    if len(covs) != 1:
        return ('holes:%d' % len(covs), None, None)
    return ('ok', frozenset(moved), covs[0])


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    variants = [(ph, sph, sah, spv, sav, es)
                for ph in (0, 1)
                for sph in (1, -1) for sah in (1, -1)
                for spv in (1, -1) for sav in (1, -1)
                for es in EDGE_SETS]
    Ecache = make_Ecache(maxn)
    T = {n: all_tilings(n) for n in range(1, maxn + 1)}
    CSn1 = {n: frozenset(cells2(n + 1)) for n in range(1, maxn + 1)}
    An1 = {n: 2 ** ((n + 1) * (n + 2) // 2) for n in range(1, maxn + 1)}
    alive = variants
    for n in range(1, maxn + 1):
        Cn = CSn1[n]
        results = []
        for v in alive:
            (ph, sph, sah, spv, sav, es) = v
            all_imgs = []
            fail = {}
            okall = True
            for t in T[n]:
                status, moved, blocks = shuffle_tiling(
                    t, n, Cn, es, ph, sph, sah, spv, sav, Ecache)
                if status != 'ok':
                    fail[status] = fail.get(status, 0) + 1
                    okall = False
                    break
                for f in fillings(blocks):
                    all_imgs.append(moved | f)
            if not okall:
                results.append((False, v, u'fail %s' % sorted(fail.items())))
                continue
            uniq = len(set(all_imgs))
            valid = all(is_tiling(im, Cn) for im in all_imgs)
            bij = (uniq == An1[n] and valid)
            results.append((bij, v, u'uniq=%d A=%d valid=%s' % (uniq, An1[n], valid)))
        nbij = sum(1 for (b, _, _) in results if b)
        print(u"=== stage n=%d: alive_in=%d ok=%d bijective=%d"
              % (n, len(alive), len(results), nbij))
        shown = 0
        for (bij, v, msg) in results:
            if bij and shown < 12:
                print(u"  bij=True phase=%d sPH=%+d sAH=%+d sPV=%+d sAV=%+d edges=%s"
                      % (v[0], v[1], v[2], v[3], v[4], v[5]))
                shown += 1
        if shown:
            for (bij, v, msg) in results:
                if not bij:
                    print(u"  sample-fail phase=%d sPH=%+d sAH=%+d sPV=%+d sAV=%+d edges=%s %s"
                          % (v[0], v[1], v[2], v[3], v[4], v[5], msg))
                    break
        alive = [v for (b, v, _) in results if b]
        if not alive:
            print(u"ALL DEAD at n=%d" % n)
            return
    print(u"FINAL survivors: %d" % len(alive))
    for v in alive:
        print(u"  phase=%d sPH=%+d sAH=%+d sPV=%+d sAV=%+d edges=%s"
              % (v[0], v[1], v[2], v[3], v[4], v[5]))


if __name__ == "__main__":
    main()
