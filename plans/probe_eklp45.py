# -*- coding: utf-8 -*-
r"""
probe_eklp45: 卡死对完全自由移动搜索.

已知: n=4 时 swap+每块自由对角 1020/1024 可修, 4 个无解 (probe_eklp39).
本 probe 对 4 个无解铺法: 卡死对的两个 domino 各自从 9 个移动
  {(0,0),(±1,0),(0,±1),(±1,±1)} 中独立选择 (81 组合/对),
联合枚举找合法组合; 同时对 48 个失败铺法聚合每对的可行 (mv1,mv2) 模式.
"""
import itertools
from collections import defaultdict


def cells2(n):
    out = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                out.append((i, j))
    return out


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
            sols.append(frozenset(chosen))
            return
        c = min(rem)
        for b in blocks:
            if c in b and b <= rem:
                rec(rem - b, chosen | {b})

    rec(frozenset(holes), frozenset())
    return sols


def swap_move(d, n):
    a, b = sorted(d)
    if (a[0] + a[1] + n) % 2 == 0:
        blk, wht = a, b
    else:
        blk, wht = b, a
    return (wht[1] - blk[1], wht[0] - blk[0])


def move_domino(d, mv):
    return frozenset(((a[0] + mv[0], a[1] + mv[1]) for a in d))


def find_stuck_pairs(t, n):
    doms = sorted(t, key=sorted)
    moved = {d: move_domino(d, swap_move(d, n)) for d in doms}
    pairs = []
    for i in range(len(doms)):
        for j in range(i + 1, len(doms)):
            d1, d2 = doms[i], doms[j]
            if moved[d1] == d2 and moved[d2] == d1:
                allc = d1 | d2
                i0 = min(x[0] for x in allc)
                j0 = min(x[1] for x in allc)
                blk = frozenset(((i0, j0), (i0 + 1, j0), (i0, j0 + 1), (i0 + 1, j0 + 1)))
                if allc == blk and len(allc) == 4:
                    pairs.append((d1, d2, blk))
    return pairs


MOVES9 = [(0, 0), (1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def joint_pairs_check(t, n, Cn1, max_pairs=3):
    """对每对卡死 domino 独立 9 选, 联合枚举 (最多 3 对, 9^6 太大则跳过).
    返回 (可行组合列表, 每对可行 (mv1,mv2) 集)."""
    doms = sorted(t, key=sorted)
    pairs = find_stuck_pairs(t, n)
    stuck = set()
    for d1, d2, blk in pairs:
        stuck.add(d1)
        stuck.add(d2)
    free_moved = [move_domino(d, swap_move(d, n)) for d in doms if d not in stuck]
    if not pairs or len(pairs) > max_pairs:
        return None, {}
    feas = {}
    good = []
    for combo in itertools.product(MOVES9, repeat=2 * len(pairs)):
        moved = list(free_moved)
        for k, (d1, d2, blk) in enumerate(pairs):
            moved.append(move_domino(d1, combo[2 * k]))
            moved.append(move_domino(d2, combo[2 * k + 1]))
        cells = []
        for d in moved:
            cells.extend(d)
        if len(cells) != len(set(cells)) or not set(cells) <= Cn1:
            continue
        holes = Cn1 - set(cells)
        sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
        if len(sols) != 1:
            continue
        good.append(combo)
        for k, (d1, d2, blk) in enumerate(pairs):
            key = tuple(sorted(blk))
            feas.setdefault(key, set()).add((combo[2 * k], combo[2 * k + 1]))
    return good, feas


def main():
    n = 4
    Tn = all_tilings(n)
    Cn1 = set(cells2(n + 1))

    def center_out_fn(blk):
        i0 = min(x[0] for x in blk)
        j0 = min(x[1] for x in blk)
        return (1 if i0 + 0.5 > 0 else -1, 1 if j0 + 0.5 > 0 else -1)

    hopeless = []
    for t in Tn:
        pairs = find_stuck_pairs(t, n)
        stuck = set()
        for d1, d2, blk in pairs:
            stuck.add(d1)
            stuck.add(d2)
        moved = [move_domino(d, swap_move(d, n)) for d in sorted(t, key=sorted) if d not in stuck]
        for d1, d2, blk in pairs:
            mv = center_out_fn(blk)
            moved.append(move_domino(d1, mv))
            moved.append(move_domino(d2, mv))
        cells = []
        for d in moved:
            cells.extend(d)
        okc = len(cells) == len(set(cells)) and set(cells) <= Cn1
        if okc:
            holes = Cn1 - set(cells)
            sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
            okc = len(sols) == 1
        if not okc:
            hopeless.append(t)
    print(u"n=4 center-out 失败铺法: %d" % len(hopeless))
    print()

    # 无解铺法: 9x9 自由搜索
    print(u"=== 4 个完全无解铺法的 81 组合搜索 ===")
    for ti, t in enumerate(hopeless):
        pairs = find_stuck_pairs(t, n)
        stuck = set()
        for d1, d2, blk in pairs:
            stuck.add(d1)
            stuck.add(d2)
        free_moved = [move_domino(d, swap_move(d, n)) for d in sorted(t, key=sorted) if d not in stuck]
        d1, d2, blk = pairs[0]
        found = []
        for mv1 in MOVES9:
            for mv2 in MOVES9:
                moved = list(free_moved) + [move_domino(d1, mv1), move_domino(d2, mv2)]
                cells = []
                for d in moved:
                    cells.extend(d)
                if len(cells) != len(set(cells)) or not set(cells) <= Cn1:
                    continue
                holes = Cn1 - set(cells)
                sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
                if len(sols) == 1:
                    found.append((mv1, mv2))
        print(u"无解 #%d: 卡死对 D1=%s D2=%s 块角=%s" % (
            ti, sorted(d1), sorted(d2), tuple(sorted(blk))))
        print(u"  mv1 的 swap=%s, mv2 的 swap=%s" % (swap_move(d1, n), swap_move(d2, n)))
        print(u"  合法 (mv1,mv2) 组合: %s" % found[:20])
        print()

    # 48 个失败铺法: 聚合每对可行 (mv1,mv2)
    print(u"=== 48 失败铺法: 每块可行 (mv1,mv2) 模式聚合 ===")
    agg = defaultdict(lambda: defaultdict(int))
    agg_tot = defaultdict(int)
    for t in hopeless:
        pairs = find_stuck_pairs(t, n)
        if len(pairs) != 1:
            continue
        good, feas = joint_pairs_check(t, n, Cn1, max_pairs=1)
        if good is None:
            continue
        for blk, mvs in feas.items():
            key = tuple(sorted(blk))
            agg_tot[key] += 1
            for p in mvs:
                agg[key][p] += 1
    for key in sorted(agg):
        print(u"块角 %s (出现 %d 个失败铺法):" % (key, agg_tot[key]))
        for (mv1, mv2), cnt in sorted(agg[key].items(), key=lambda x: -x[1])[:12]:
            print(u"   (mv1=%s, mv2=%s): %d" % (mv1, mv2, cnt))


if __name__ == "__main__":
    main()
