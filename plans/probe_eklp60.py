# -*- coding: utf-8 -*-
r"""
probe_eklp60: deviation analysis around the swap rule.

Background: swap rule (perpendicular slide, coloring (i+j+n)%2, chirality
H black-left -> +i / V black-top -> +j) is bijective at n=1,2,3 but fails at
n=4. At n=2 exactly 2 tilings fail; their valid fixes move a stuck PAIR
diagonally. This probe:

1. For each tiling (n = 2..maxn): apply swap -> valid?
2. If invalid: find ALL fixes deviating in <= 2 dominoes (9 moves each).
3. Classify each fix:
   - deviators adjacent? parallel? place-swapping under swap?
     (place-swap: img_i == cells(doms[j]) and img_j == cells(doms[i]))
   - shared delta (m1 == m2)? diagonal delta (in {(+-1,+-1)}^2)?
4. Also compute outward-perp validity per tiling to compare failure sets.
"""
import sys
from itertools import combinations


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


def outward_mv(d):
    (p, q) = sorted(d)
    if p[0] == q[0]:
        return (1 if p[0] >= 0 else -1, 0)
    return (0, 1 if p[1] >= 0 else -1)


MOVES9 = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]


def analyze(t, n, Cn1, mvfun):
    doms = sorted(t, key=sorted)
    k = len(doms)
    base = [mvfun(d, n) if mvfun is swap_mv else mvfun(d) for d in doms]
    imgs = [frozenset((a[0] + m[0], a[1] + m[1]) for a in d)
            for d, m in zip(doms, base)]
    base_occ = frozenset().union(*imgs)

    def check(occ):
        if len(occ) != 2 * k:
            return False
        if not occ <= Cn1:
            return False
        holes = Cn1 - occ
        sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
        return len(sols) == 1

    base_ok = check(base_occ)
    fixes = []
    if not base_ok:
        for i in range(k):
            occ0 = base_occ - imgs[i]
            for mv in MOVES9:
                if mv == base[i]:
                    continue
                img = frozenset((a[0] + mv[0], a[1] + mv[1]) for a in doms[i])
                if check(occ0 | img):
                    fixes.append(((i,), (mv,)))
        for (i, j) in combinations(range(k), 2):
            occ0 = base_occ - imgs[i] - imgs[j]
            for m1 in MOVES9:
                img1 = frozenset((a[0] + m1[0], a[1] + m1[1]) for a in doms[i])
                if img1 & occ0:
                    continue
                for m2 in MOVES9:
                    img2 = frozenset((a[0] + m2[0], a[1] + m2[1]) for a in doms[j])
                    occ = occ0 | img1 | img2
                    if len(occ) != 2 * k:
                        continue
                    if check(occ):
                        fixes.append(((i, j), (m1, m2)))
    return doms, base, base_ok, fixes


def cells_of(doms, idx):
    return frozenset(doms[idx])


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    for n in range(2, maxn + 1):
        Tn = all_tilings(n)
        Cn1 = frozenset(cells2(n + 1))
        print(u"=== n=%d (%d tilings) ===" % (n, len(Tn)))
        fail_swap = []
        fail_out = []
        info = []
        for t in Tn:
            doms, base, ok, fixes = analyze(t, n, Cn1, swap_mv)
            if not ok:
                fail_swap.append(t)
                info.append((t, doms, base, fixes))
            doms2, base2, ok2, _ = analyze(t, n, Cn1, outward_mv)
            if not ok2:
                fail_out.append(t)
        both = len(set(fail_swap) & set(fail_out))
        print(u"swap-fail=%d outward-fail=%d both=%d" % (
            len(fail_swap), len(fail_out), both))
        n1dev = n2dev = n0dev = 0
        pair_fix_stats = {u"adj_par": 0, u"swap_places": 0, u"shared": 0,
                          u"diag": 0, u"total": 0}
        for (t, doms, base, fixes) in info:
            singles = [f for f in fixes if len(f[0]) == 1]
            pairs = [f for f in fixes if len(f[0]) == 2]
            if singles:
                n1dev += 1
            elif pairs:
                n2dev += 1
            else:
                n0dev += 1
            if n <= 3:
                print(u"铺法 %s" % [sorted(d) for d in doms])
                print(u"  base=%s" % (base,))
                print(u"  fixes: 1-dev=%d 2-dev=%d" % (len(singles), len(pairs)))
                for (idxs, mvs) in (singles + pairs)[:24]:
                    print(u"    dev %s -> %s" % (idxs, mvs))
            for (idxs, mvs) in pairs:
                (i, j) = idxs
                pair_fix_stats[u"total"] += 1
                di, dj = doms[i], doms[j]

                def orient(d):
                    (p, q) = sorted(d)
                    return "H" if p[0] == q[0] else "V"
                adj = any(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
                          for a in di for b in dj)
                if adj and orient(di) == orient(dj):
                    pair_fix_stats[u"adj_par"] += 1
                # place-swap under base?
                img_i = frozenset((a[0] + base[i][0], a[1] + base[i][1]) for a in di)
                img_j = frozenset((a[0] + base[j][0], a[1] + base[j][1]) for a in dj)
                if img_i == frozenset(dj) and img_j == frozenset(di):
                    pair_fix_stats[u"swap_places"] += 1
                if mvs[0] == mvs[1]:
                    pair_fix_stats[u"shared"] += 1
                if mvs[0] in ((-1, -1), (-1, 1), (1, -1), (1, 1)) and \
                   mvs[1] in ((-1, -1), (-1, 1), (1, -1), (1, 1)):
                    pair_fix_stats[u"diag"] += 1
        print(u"统计: 仅1-dev可修=%d 仅2-dev可修=%d 无fix(<=2)=%d" % (
            n1dev, n2dev, n0dev))
        print(u"pair-fix 分类: total=%d adj+parallel=%d place-swap=%d shared-delta=%d both-diag=%d" % (
            pair_fix_stats[u"total"], pair_fix_stats[u"adj_par"],
            pair_fix_stats[u"swap_places"], pair_fix_stats[u"shared"],
            pair_fix_stats[u"diag"]))


if __name__ == "__main__":
    main()
