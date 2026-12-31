# -*- coding: utf-8 -*-
r"""
probe_eklp61: swap + stuck-2x2-block diagonal slide — the EKLP mechanism candidate.

Hypothesis (from probe_eklp60):
  - base move: swap (perpendicular, coloring (i+j+n)%2, H black-right->north(-i),
    H black-left->south(+i), V black-top->east(+j), V black-bottom->west(-j))
  - collisions under base = exactly "stuck pairs": mutual place-swaps between
    adjacent parallel dominoes = fully-tiled 2x2 blocks.
  - fix: each stuck 2x2 block slides DIAGONALLY by shared delta; all other
    dominoes slide perpendicular.  No deletion; holes = exactly n+1 blocks.

This probe, for n=2..maxn:
  1. per tiling: find stuck pairs (mutual place-swap) and ALL fully-tiled 2x2
     blocks; verify they coincide; verify no other collisions.
  2. enumerate all 4^k delta-assignments (k = #stuck blocks); collect valid ones
     (disjoint images in AD(n+1), holes exactly n+1 blocks, unique cover).
  3. report per-tiling validity counts and the delta values used, keyed by
     block geometry (centroid, orientation), to spot a deterministic rule.
  4. global bijection check across all tilings.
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


DIAGS = [(-1, -1), (-1, 1), (1, -1), (1, 1)]


def analyze_tiling(t, n, Cn1):
    doms = sorted(t, key=sorted)
    k = len(doms)
    cellidx = {}
    for idx, d in enumerate(doms):
        for c in d:
            cellidx[c] = idx
    base = [swap_mv(d, n) for d in doms]
    imgs = [frozenset((a[0] + m[0], a[1] + m[1]) for a in d)
            for d, m in zip(doms, base)]
    # stuck pairs: mutual place-swap
    stuck = []
    for i in range(k):
        for j in range(k):
            if i < j and imgs[i] == frozenset(doms[j]) and imgs[j] == frozenset(doms[i]):
                stuck.append((i, j))
    # other collisions?
    occ = {}
    collisions_other = []
    for i in range(k):
        for c in imgs[i]:
            if c in occ and occ[c] != i:
                pair = (min(occ[c], i), max(occ[c], i))
                if pair not in stuck:
                    collisions_other.append(pair)
            else:
                occ[c] = i
    # fully-tiled 2x2 blocks of the tiling
    blocks22 = []
    for (i, j) in cells2(n):
        blk = frozenset(((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)))
        if blk <= t:
            # blocked if the 4 cells form 2 dominoes of t
            ds = [d for d in doms if d <= blk]
            if len(ds) == 2:
                blocks22.append((frozenset(((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1))), tuple(sorted(doms.index(d) for d in ds))))
    stuck_as_sets = [frozenset(doms[i]) | frozenset(doms[j]) for (i, j) in stuck]
    blocks_as_sets = [b for (b, _) in blocks22]
    same = (sorted(stuck_as_sets) == sorted(blocks_as_sets))
    # enumerate delta assignments
    valid = []
    if not stuck:
        occupied = frozenset().union(*imgs)
        ok = (len(occupied) == 2 * k and occupied <= Cn1)
        if ok:
            holes = Cn1 - occupied
            sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
            if len(sols) == 1:
                valid.append(((), sols[0]))
    else:
        for deltas in product(DIAGS, repeat=len(stuck)):
            imgs2 = list(imgs)
            for (ii, jj), dl in zip(stuck, deltas):
                imgs2[ii] = frozenset((a[0] + dl[0], a[1] + dl[1]) for a in doms[ii])
                imgs2[jj] = frozenset((a[0] + dl[0], a[1] + dl[1]) for a in doms[jj])
            occupied = frozenset().union(*imgs2)
            if len(occupied) != 2 * k or not occupied <= Cn1:
                continue
            holes = Cn1 - occupied
            sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
            if len(sols) == 1:
                valid.append((deltas, sols[0]))
    return doms, base, stuck, blocks22, same, collisions_other, valid


def block_info(doms, pair, delta):
    (i, j) = pair
    blk = frozenset(doms[i]) | frozenset(doms[j])
    ci = sum(c[0] for c in blk) / 4.0
    cj = sum(c[1] for c in blk) / 4.0
    (p, q) = sorted(doms[i])
    orient = "H" if p[0] == q[0] else "V"
    return (orient, ci, cj, delta)


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    for n in range(2, maxn + 1):
        Tn = all_tilings(n)
        Cn1 = frozenset(cells2(n + 1))
        print(u"=== n=%d (%d tilings) ===" % (n, len(Tn)))
        n_nostuck = n_stuck = n_invalid = 0
        delta_patterns = {}
        total_valid_combos = 0
        all_imgs = []
        per_tiling = []
        for t in Tn:
            doms, base, stuck, blocks22, same, colo, valid = analyze_tiling(t, n, Cn1)
            if not same:
                print(u"!! stuck!=blocks22 for tiling %s" % [sorted(d) for d in doms])
            if colo:
                print(u"!! non-stuck collisions %s in %s" % (colo, [sorted(d) for d in doms]))
            if not stuck:
                n_nostuck += 1
                if not valid:
                    n_invalid += 1
                    print(u"!! no-stuck tiling INVALID: %s" % [sorted(d) for d in doms])
                else:
                    for f in fillings_from(valid[0][1]):
                        all_imgs.append(frozenset(list(imgs_of(doms, base, ())) + list(f)))
                    per_tiling.append((t, ()))
            else:
                n_stuck += 1
                if not valid:
                    n_invalid += 1
                    print(u"!! stuck tiling NO valid delta: %s stuck=%s" % (
                        [sorted(d) for d in doms], stuck))
                else:
                    total_valid_combos += len(valid)
                    for (deltas, blocks) in valid:
                        infos = [block_info(doms, pr, dl) for pr, dl in zip(stuck, deltas)]
                        key = tuple(sorted((o, ci, cj, dl) for (o, ci, cj, dl) in infos))
                        delta_patterns.setdefault(key, 0)
                        delta_patterns[key] += 1
        print(u"no-stuck=%d stuck=%d invalid=%d; total valid delta-combos=%d" % (
            n_nostuck, n_stuck, n_invalid, total_valid_combos))
        if n <= 3:
            print(u"delta patterns (orient, ci, cj, delta) -> count:")
            for key in sorted(delta_patterns):
                print(u"   %s -> %d" % (key, delta_patterns[key]))


def imgs_of(doms, base, deltas):
    return [frozenset((a[0] + m[0], a[1] + m[1]) for a in d) for d, m in zip(doms, base)]


def fillings_from(blocks):
    per = []
    for b in blocks:
        bs = sorted(b)
        (i, j) = bs[0]
        per.append([(frozenset(((i, j), (i, j + 1))), frozenset(((i + 1, j), (i + 1, j + 1)))),
                    (frozenset(((i, j), (i + 1, j))), frozenset(((i, j + 1), (i + 1, j + 1))))])
    out = [frozenset()]
    for opts in per:
        out = [frozenset(list(s) + list(pair)) for s in out for pair in opts]
    return out


if __name__ == "__main__":
    main()
