# -*- coding: utf-8 -*-
r"""
probe_eklp64: search the deterministic delta-table for stuck 2x2 blocks.

Base rule (verified bijective-structure n<=3 in probe_eklp62):
  coloring black: (i+j+n) % 2 == 0
  H domino {(r,c),(r,c+1)}: black west -> (+1,0) [south]; black east -> (-1,0) [north]
  V domino {(r,c),(r+1,c)}: black north -> (0,+1) [east]; black south -> (0,-1) [west]
Stuck pair = two dominoes that mutually place-swap under base
  (= fully-tiled 2x2 block with black squares on the MAIN diagonal).
Exception: stuck block moves DIAGONALLY as a unit by delta = f(key),
  key = (orient of the two dominoes, sign(ci), sign(cj)), centroid (ci,cj).

This probe enumerates ALL 4^8 delta tables, staged:
  stage n=2: both stuck tilings valid (holes = 3 blocks unique cover)
  stage n=3: all 64 tilings valid
  stage n=4: all 1024 tilings valid + global bijection with T(5)
Prints surviving tables at each stage.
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


def img_of(d, mv):
    return frozenset((a[0] + mv[0], a[1] + mv[1]) for a in d)


def tiling_images(t, n, Cn1, table):
    """Apply base+stuck-exception. Return (status, kept_imgs, blocks)."""
    doms = sorted(t, key=sorted)
    k = len(doms)
    base = [swap_mv(d, n) for d in doms]
    imgs = [img_of(d, m) for d, m in zip(doms, base)]
    stuck = []
    for i in range(k):
        for j in range(i + 1, k):
            if imgs[i] == frozenset(doms[j]) and imgs[j] == frozenset(doms[i]):
                stuck.append((i, j))
    final = list(imgs)
    for (i, j) in stuck:
        blk = frozenset(doms[i]) | frozenset(doms[j])
        bs = sorted(blk)
        ci = (bs[0][0] + bs[3][0]) / 2.0
        cj = (bs[0][1] + bs[3][1]) / 2.0
        (p, q) = sorted(doms[i])
        orient = "H" if p[0] == q[0] else "V"
        key = (orient, 1 if ci > 0 else -1, 1 if cj > 0 else -1)
        dl = table[key]
        final[i] = img_of(doms[i], dl)
        final[j] = img_of(doms[j], dl)
    occ = frozenset().union(*final) if final else frozenset()
    if len(occ) != 2 * k:
        return ('collision', None, None)
    if not occ <= Cn1:
        return ('oob', None, None)
    holes = Cn1 - occ
    sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    if len(sols) != 1:
        return ('holes', None, None)
    return ('ok', final, sols[0])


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


KEYS = [(o, s1, s2) for o in "HV" for s1 in (-1, 1) for s2 in (-1, 1)]
DELTAS = [(-1, -1), (-1, 1), (1, -1), (1, 1)]


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    # precompute tilings per order
    T = {}
    for n in range(2, maxn + 1):
        T[n] = all_tilings(n)
    Cn1 = {n: frozenset(cells2(n + 1)) for n in range(2, maxn + 1)}
    tables = [dict(zip(KEYS, combo)) for combo in product(DELTAS, repeat=len(KEYS))]
    print(u"total tables: %d" % len(tables))
    for n in range(2, maxn + 1):
        Tn1 = all_tilings(n + 1)
        Tn1set = set(Tn1)
        survivors = []
        for table in tables:
            all_imgs = []
            okall = True
            for t in T[n]:
                status, kept, blocks = tiling_images(t, n, Cn1[n], table)
                if status != 'ok':
                    okall = False
                    break
                moved = frozenset(kept)  # each kept[i] is one domino (frozenset of 2 cells)
                for f in fillings(blocks):
                    all_imgs.append(moved | f)
            if not okall:
                continue
            uniq = len(set(all_imgs))
            bij = (uniq == len(Tn1) and set(all_imgs) == Tn1set)
            survivors.append((table, bij))
        print(u"=== n=%d: survivors=%d (bijective=%d)" % (
            n, len(survivors), sum(1 for _, b in survivors if b)))
        for (table, bij) in survivors[:20]:
            pretty = ", ".join(u"%s(%+d,%+d)->%s" % (o, s1, s2, table[(o, s1, s2)])
                               for (o, s1, s2) in KEYS)
            print(u"  bij=%s %s" % (bij, pretty))
        tables = [t for t, _ in survivors]
        if not tables:
            print(u"DEAD at n=%d" % n)
            return
    print(u"FINAL survivors: %d" % len(tables))


if __name__ == "__main__":
    main()
