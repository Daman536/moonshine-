# -*- coding: utf-8 -*-
r"""
probe_eklp63: stuck-pair local-move framework — full backtracking at n=2..4.

Framework: base = swap (perpendicular, coloring (i+j+n)%2). Dominoes involved
in stuck pairs (mutual place-swaps) are FREE (9 unit moves each); all others
fixed at swap. Backtrack with collision pruning; leaf test: holes = exactly
n+1 disjoint 2x2 blocks with unique exact cover.

Reports:
  - tilings with 0 valid assignments  -> framework dead
  - valid-assignment counts
  - per stuck-pair option sets (projection of all valid assignments),
    keyed by pair geometry, to extract the deterministic rule
  - global bijection over all tilings' full images (one assignment per
    tiling chosen deterministically = first valid)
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


def swap_mv(d, n):
    blk = wht = None
    for c in d:
        if (c[0] + c[1] + n) % 2 == 0:
            blk = c
        else:
            wht = c
    return (wht[1] - blk[1], wht[0] - blk[0])


MOVES9 = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]


def img_of(d, mv):
    return frozenset((a[0] + mv[0], a[1] + mv[1]) for a in d)


def pair_geometry(doms, i, j):
    """Classify stuck pair: orientation + relative position.
    H-H: A.row < B.row -> 'HH';  V-V: A.col < B.col -> 'VV'.
    Returns (kind, ci, cj) centroid of the 2x2 block."""
    a, b = doms[i], doms[j]
    (pa, qa) = sorted(a)
    (pb, qb) = sorted(b)
    oa = "H" if pa[0] == qa[0] else "V"
    blk = frozenset(a) | frozenset(b)
    bs = sorted(blk)
    ci = (bs[0][0] + bs[3][0]) / 2.0
    cj = (bs[0][1] + bs[3][1]) / 2.0
    if oa == "H":
        kind = "HH" if pa[0] < pb[0] else "HHr"  # A above or below B
    else:
        kind = "VV" if pa[1] < pb[1] else "VVr"
    return (kind, ci, cj)


def search_tiling(t, n, Cn1):
    doms = sorted(t, key=sorted)
    k = len(doms)
    base = [swap_mv(d, n) for d in doms]
    base_imgs = [img_of(d, m) for d, m in zip(doms, base)]
    # stuck pairs
    stuck = []
    for i in range(k):
        for j in range(i + 1, k):
            if base_imgs[i] == frozenset(doms[j]) and base_imgs[j] == frozenset(doms[i]):
                stuck.append((i, j))
    stuck_doms = sorted(set(x for p in stuck for x in p))
    free = stuck_doms
    fixed_imgs = {}
    fixed_occ = frozenset()
    ok_fixed = True
    occ_map = {}
    for i in range(k):
        if i in free:
            continue
        for c in base_imgs[i]:
            if c in occ_map:
                ok_fixed = False
                break
            occ_map[c] = i
        if not ok_fixed:
            break
        fixed_imgs[i] = base_imgs[i]
    if not ok_fixed:
        return doms, stuck, [], "fixed-collision"
    fixed_occ = frozenset(occ_map)
    # backtrack over free dominoes
    valid = []
    nf = len(free)
    opts = {i: [(mv, img_of(doms[i], mv)) for mv in MOVES9] for i in free}

    def rec(idx, occupied, combo):
        if idx == nf:
            holes = Cn1 - occupied
            sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
            if len(sols) == 1:
                valid.append(tuple(combo))
            return
        i = free[idx]
        for mv, im in opts[i]:
            if im & occupied:
                continue
            rec(idx + 1, occupied | im, combo + [(i, mv)])

    rec(0, fixed_occ, [])
    return doms, stuck, valid, "ok"


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    Tn1_cache = {}
    opt_stats = {}
    n_total_valid_combos = 0
    for n in range(2, maxn + 1):
        Tn = all_tilings(n)
        if n + 1 not in Tn1_cache:
            Tn1_cache[n + 1] = all_tilings(n + 1)
        Tn1 = Tn1_cache[n + 1]
        Cn1 = frozenset(cells2(n + 1))
        n_zero = 0
        n_ok = 0
        combo_hist = {}
        all_first_imgs = []
        for t in Tn:
            doms, stuck, valid, status = search_tiling(t, n, Cn1)
            if status != "ok" or not valid:
                n_zero += 1
                print(u"!! n=%d tiling NO valid assignment (%s): stuck=%s doms=%s" % (
                    n, status, stuck, [sorted(d) for d in doms]))
                continue
            n_ok += 1
            combo_hist[len(valid)] = combo_hist.get(len(valid), 0) + 1
            n_total_valid_combos += len(valid)
            # record per-pair options used
            used = {}
            for combo in valid:
                for (i, mv) in combo:
                    used.setdefault(i, set()).add(mv)
            for (i, j) in stuck:
                kind, ci, cj = pair_geometry(doms, i, j)
                opts_i = sorted(used.get(i, set()))
                opts_j = sorted(used.get(j, set()))
                key = (kind, ci, cj)
                opt_stats.setdefault((n, key), [set(), set()])
                opt_stats[(n, key)][0].update(opts_i)
                opt_stats[(n, key)][1].update(opts_j)
            # first valid assignment -> images for bijection check
            combo = valid[0]
            mvmap = dict(combo)
            imgs = []
            for i in range(len(doms)):
                if i in mvmap:
                    imgs.append(img_of(doms[i], mvmap[i]))
                else:
                    imgs.append(img_of(doms[i], swap_mv(doms[i], n)))
            occ = frozenset().union(*imgs)
            holes = Cn1 - occ
            sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
            blocks = sols[0]
            kept = imgs
            per = []
            for b in blocks:
                bs = sorted(b)
                (r, c) = bs[0]
                per.append([(frozenset(((r, c), (r, c + 1))), frozenset(((r + 1, c), (r + 1, c + 1)))),
                            (frozenset(((r, c), (r + 1, c))), frozenset(((r, c + 1), (r + 1, c + 1))))])
            fills = [frozenset()]
            for o in per:
                fills = [frozenset(list(s) + list(pair)) for s in fills for pair in o]
            for f in fills:
                all_first_imgs.append(frozenset([im for im in kept] + [f]) if False else frozenset(list(sum([list(x) for x in kept], [])) + list(f)))
        total = len(all_first_imgs)
        uniq = len(set(all_first_imgs))
        bijective = (uniq == len(Tn1) and set(all_first_imgs) == set(Tn1))
        print(u"=== n=%d: valid=%d/%d zero=%d combos_hist=%s bij(first-choice)=%s fill=%d uniq=%d" % (
            n, n_ok, len(Tn), n_zero, sorted(combo_hist.items()), bijective, total, uniq))
    print(u"total valid combos over all n: %d" % n_total_valid_combos)
    print(u"--- per-pair option sets (n, kind, ci, cj) -> domino-A opts / domino-B opts ---")
    for (n, key) in sorted(opt_stats):
        sa, sb = opt_stats[(n, key)]
        print(u"n=%d %s ci=%+.1f cj=%+.1f A=%s B=%s" % (
            n, key[0], key[1], key[2], sorted(sa), sorted(sb)))


if __name__ == "__main__":
    main()
