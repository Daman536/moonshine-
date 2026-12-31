# -*- coding: utf-8 -*-
r"""
probe_eklp71: full sweep of slide+delete mechanisms with CORRECT criterion.

Key fixes vs earlier probes:
  (a) holes may form MORE than n+1 blocks when deletion happens:
      holes = 4(n+1) + 2d cells = (n+1 + d/2) blocks. Earlier probes
      demanded exactly n+1 blocks, killing every deletion variant.
  (b) deletion is only FORCED when slides can EXIT AD(n+1); unit
      perpendicular moves never exit, but diagonal moves do.

Sweep dimensions:
  move table: key in {('H','W'),('H','E'),('V','T'),('V','B')} (black-cell
    position), mv in the 8 neighbors -> 8^4 = 4096 tables
  phase in {0,1}: black iff (i+j+n+phase) % 2 == 0
  deletion: 'exit' (image not subset of AD(n+1)), 'none', or 'b<subset>'
    (black cell on boundary edges of AD(n), subset of NESW, 16 options)

Criterion per stage n:
  - images of kept dominoes collision-free, inside AD(n+1)
    (pass-through exchanges are fine: disjoint images)
  - holes admit a UNIQUE exact cover by 2x2 blocks (any block count)
  - all fillings over all tilings: distinct, count == A(n+1),
    each a valid tiling of AD(n+1)  => global bijectivity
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


KEYS = [('H', 'W'), ('H', 'E'), ('V', 'T'), ('V', 'B')]
NEIGH = [(dr, dc) for dr in (-1, 0, 1) for dc in (-1, 0, 1) if (dr, dc) != (0, 0)]

DEL_RULES = ['exit', 'none'] + \
            ['b' + ''.join(s) for r in range(1, 5)
             for s in product('NESW', repeat=r)]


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


def eval_variant(n, T, Cn1, An1, table, phase, drule, Ecache):
    """Return (ok, bij, ndel_hist, detail). ok=False -> some tiling invalid."""
    bsets = None
    if drule.startswith('b') and drule != 'b':
        bsets = []
        for name in drule[1:]:
            bsets.append(Ecache[n][name])
    all_imgs = []
    ndel_hist = {}
    for t in T:
        moved = []
        ndel = 0
        for d in t:
            (a, b) = sorted(d)
            ba = ((a[0] + a[1] + n + phase) % 2 == 0)
            blk, wht = (a, b) if ba else (b, a)
            if bsets is not None and any(blk in bs for bs in bsets):
                ndel += 1
                continue
            if blk[0] == wht[0]:
                key = ('H', 'W' if blk[1] < wht[1] else 'E')
            else:
                key = ('V', 'T' if blk[0] < wht[0] else 'B')
            mv = table[key]
            im = frozenset((c[0] + mv[0], c[1] + mv[1]) for c in d)
            if drule == 'exit' and not im <= Cn1:
                ndel += 1
                continue
            moved.append(im)
        ndel_hist[ndel] = ndel_hist.get(ndel, 0) + 1
        occ = frozenset().union(*moved) if moved else frozenset()
        if len(occ) != 2 * len(moved) or not occ <= Cn1:
            return (False, False, ndel_hist, 'collision/oob')
        holes = Cn1 - occ
        sols = exact_cover_2x2(holes)
        if len(sols) != 1:
            return (False, False, ndel_hist, 'holes:%d' % len(sols))
        for f in fillings(sols[0]):
            all_imgs.append(frozenset(moved) | f)
    uniq = len(set(all_imgs))
    valid = all(is_tiling(im, Cn1) for im in all_imgs)
    bij = (uniq == An1 and valid)
    return (True, bij, ndel_hist, 'uniq=%d A=%d' % (uniq, An1))


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    Ecache = make_Ecache(maxn)
    T = {n: all_tilings(n) for n in range(1, maxn + 1)}
    CSn1 = {n: frozenset(cells2(n + 1)) for n in range(1, maxn + 1)}
    An1 = {n: 2 ** ((n + 1) * (n + 2) // 2) for n in range(1, maxn + 1)}
    variants = [(table, phase, drule)
                for table in product(NEIGH, repeat=4)
                for phase in (0, 1)
                for drule in DEL_RULES]
    print(u"variants: %d (tables=%d x phase=2 x del=%d)"
          % (len(variants), len(NEIGH) ** 4, len(DEL_RULES)))
    alive = variants
    for n in range(1, maxn + 1):
        nxt = []
        samples = []
        for v in alive:
            ok, bij, ndh, detail = eval_variant(
                n, T[n], CSn1[n], An1[n], dict(zip(KEYS, v[0])), v[1], v[2], Ecache)
            if ok:
                nxt.append((v, bij, ndh, detail))
        nbij = sum(1 for (_, b, _, _) in nxt if b)
        print(u"=== stage n=%d: alive=%d valid-only=%d bijective=%d"
              % (n, len(nxt), len(nxt), nbij))
        shown = 0
        for (v, bij, ndh, detail) in nxt:
            if bij and shown < 10:
                print(u"  bij=True table=%s phase=%d del=%s ndel_hist=%s (%s)"
                      % (dict(zip(KEYS, v[0])), v[1], v[2], sorted(ndh.items()), detail))
                shown += 1
        if shown == 0 and nxt:
            for (v, bij, ndh, detail) in nxt[:5]:
                print(u"  valid-not-bij table=%s phase=%d del=%s ndel_hist=%s (%s)"
                      % (dict(zip(KEYS, v[0])), v[1], v[2], sorted(ndh.items()), detail))
        alive = [v for (v, b, _, _) in nxt if b]
        if not alive:
            print(u"ALL DEAD at n=%d" % n)
            return
    print(u"FINAL survivors: %d" % len(alive))
    for v in alive[:20]:
        print(u"  table=%s phase=%d del=%s" % (dict(zip(KEYS, v[0])), v[1], v[2]))


if __name__ == "__main__":
    main()
