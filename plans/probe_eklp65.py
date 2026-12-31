# -*- coding: utf-8 -*-
r"""
probe_eklp65: test the TRUE EKLP mechanism = PARALLEL slide.

Classical rule:
  1. checkerboard-color AD(n); each domino has one black cell.
  2. delete every domino whose black cell lies on chosen boundary edges
     (classically: N and E).
  3. slide every remaining domino one step ALONG ITS AXIS toward its black
     cell (H dominoes move E/W, V dominoes move N/S).
  4. holes form disjoint 2x2 blocks; fill each block with 2 dominoes.

Why this family: parallel slide can NEVER produce stuck pairs (two stacked
parallel dominoes have diagonal black cells, hence slide APART), unlike the
perpendicular/diagonal families that all hit stuck-pair walls at n=4.

Sweep: phase (which parity is black) x sign (toward/away black) x
deletion edge-set (6 options). Staged n=1..maxn.
Bijection check WITHOUT enumerating T(n+1): images must be distinct,
count == A(n+1) = 2^((n+1)(n+2)/2), and each image a valid tiling of AD(n+1).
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


def shuffle_tiling(t, n, Cn1, edgeset, phase, sign, Ecache):
    """Return (status, moved_dominos_frozenset, blocks, ndel)."""
    doms = sorted(t, key=sorted)
    bset = set()
    for name in edgeset:
        bset |= Ecache[n][name]
    moved = []
    ndel = 0
    for d in doms:
        (a, b) = sorted(d)
        ba = ((a[0] + a[1] + n + phase) % 2 == 0)
        blk, wht = (a, b) if ba else (b, a)
        if blk in bset:
            ndel += 1
            continue
        mv = (sign * (blk[0] - wht[0]), sign * (blk[1] - wht[1]))
        moved.append(frozenset((c[0] + mv[0], c[1] + mv[1]) for c in d))
    occ = frozenset().union(*moved) if moved else frozenset()
    if len(occ) != 2 * len(moved):
        return ('collision', None, None, ndel)
    if not occ <= Cn1:
        return ('oob', None, None, ndel)
    holes = Cn1 - occ
    sols = exact_cover_2x2(holes)
    if len(sols) != 1:
        return ('holes:%d' % len(sols), None, None, ndel)
    return ('ok', frozenset(moved), sols[0], ndel)


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    variants = [(ph, sg, es) for ph in (0, 1) for sg in (1, -1) for es in EDGE_SETS]
    T = {n: all_tilings(n) for n in range(1, maxn + 1)}
    CSn1 = {n: frozenset(cells2(n + 1)) for n in range(1, maxn + 1)}
    An1 = {n: 2 ** ((n + 1) * (n + 2) // 2) for n in range(1, maxn + 1)}
    Ecache = {}
    for n in range(1, maxn + 1):
        cs = set(cells2(n))
        Ecache[n] = {
            'N': frozenset(c for c in cs if (c[0] - 1, c[1]) not in cs),
            'S': frozenset(c for c in cs if (c[0] + 1, c[1]) not in cs),
            'E': frozenset(c for c in cs if (c[0], c[1] + 1) not in cs),
            'W': frozenset(c for c in cs if (c[0], c[1] - 1) not in cs),
        }
    alive = list(variants)
    for n in range(1, maxn + 1):
        Cn = CSn1[n]
        results = []
        for (ph, sg, es) in alive:
            all_imgs = []
            fail = {}
            okall = True
            for t in T[n]:
                status, moved, blocks, ndel = shuffle_tiling(t, n, Cn, es, ph, sg, Ecache)
                if status != 'ok':
                    fail[status] = fail.get(status, 0) + 1
                    okall = False
                    break
                for f in fillings(blocks):
                    all_imgs.append(moved | f)
            if not okall:
                results.append((False, (ph, sg, es),
                                u'fail %s' % sorted(fail.items())))
                continue
            uniq = len(set(all_imgs))
            valid = all(is_tiling(im, Cn) for im in all_imgs)
            bij = (uniq == An1[n] and valid)
            results.append((bij, (ph, sg, es),
                            u'uniq=%d A=%d valid=%s' % (uniq, An1[n], valid)))
        print(u"=== stage n=%d (|T|=%d)" % (n, len(T[n])))
        for (bij, v, msg) in results:
            print(u"  bij=%s phase=%d sign=%+d edges=%s  %s" % (bij, v[0], v[1], v[2], msg))
        alive = [v for (bij, v, msg) in results if bij]
        if not alive:
            print(u"ALL DEAD at n=%d" % n)
            return
    print(u"FINAL survivors: %d" % len(alive))
    for v in alive:
        print(u"  phase=%d sign=%+d edges=%s" % (v[0], v[1], v[2]))


if __name__ == "__main__":
    main()
