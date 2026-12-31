# -*- coding: utf-8 -*-
r"""
probe_eklp37: n=4 卡死对 delta 规则拟合.

已知 (probe_eklp36): stay 失败 (n=2 就 48/64); center-out n=1..3 全过, n=4 差 48.
已知 (probe_eklp32): n=4 时中心块 ((-1,-1),(-1,0),(0,-1),(0,0)) 不可用 delta=(1,1).

本 probe:
  对 n=4 每个铺法, 对每个卡死块从 5 个候选 mv {stay,(1,1),(1,-1),(-1,1),(-1,-1)}
  联合枚举 (product), 记录:
    a) 每个铺法是否至少一个联合组合合法;
    b) 每个 (块位置, delta) 出现在合法组合中的频次 -> 可行集表;
  输出按块位置聚合的可行 delta 集合, 尝试拟合位置规则.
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


CANDS = [(0, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def enumerate_joint(t, n, Cn1):
    """对单个铺法, 联合枚举每块 delta. 返回 (合法组合列表, 每块可行delta集 dict)."""
    doms = sorted(t, key=sorted)
    pairs = find_stuck_pairs(t, n)
    stuck = set()
    for d1, d2, blk in pairs:
        stuck.add(d1)
        stuck.add(d2)
    free_moved = [move_domino(d, swap_move(d, n)) for d in doms if d not in stuck]
    if not pairs:
        cells = []
        for d in free_moved:
            cells.extend(d)
        if len(cells) != len(set(cells)) or not set(cells) <= Cn1:
            return [], {}
        holes = Cn1 - set(cells)
        sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
        return ([None] if len(sols) == 1 else []), {}
    blocks = [blk for _, _, blk in pairs]
    feas = {blk: set() for blk in blocks}
    good = []
    for combo in itertools.product(CANDS, repeat=len(pairs)):
        moved = list(free_moved)
        for (d1, d2, blk), mv in zip(pairs, combo):
            moved.append(move_domino(d1, mv))
            moved.append(move_domino(d2, mv))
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
        for blk, mv in zip(blocks, combo):
            feas[blk].add(mv)
    return good, feas


def main():
    n = 4
    Tn = all_tilings(n)
    Cn1 = set(cells2(n + 1))
    # 聚合: 块位置(用 min 角 (i0,j0)) -> delta -> 出现次数 / 总枚举次数
    agg = defaultdict(lambda: defaultdict(int))
    agg_tot = defaultdict(int)
    n_good_tilings = 0
    n_bad_tilings = 0
    # center-out 模式下的失败铺法列表
    def center_out_fn(blk):
        i0 = min(x[0] for x in blk)
        j0 = min(x[1] for x in blk)
        return (1 if i0 + 0.5 > 0 else -1, 1 if j0 + 0.5 > 0 else -1)

    co_fail = []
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
            co_fail.append(t)

    print(u"n=4 center-out 失败铺法数: %d" % len(co_fail))
    print()
    # 只对这些失败铺法做联合枚举 (其余铺法在 center-out 下已合法)
    for t in co_fail:
        good, feas = enumerate_joint(t, n, Cn1)
        if good:
            n_good_tilings += 1
        else:
            n_bad_tilings += 1
        for blk, mvs in feas.items():
            key = tuple(sorted(blk))
            agg_tot[key] += 1
            for mv in mvs:
                agg[key][mv] += 1

    print(u"失败铺法中: 有合法组合=%d, 完全无解=%d" % (n_good_tilings, n_bad_tilings))
    print()
    print(u"=== 各块位置可行 delta 表 (仅失败铺法) ===")
    for key in sorted(agg):
        mvs = agg[key]
        tot = agg_tot[key]
        items = u", ".join(u"%s:%d" % (mv, cnt) for mv, cnt in sorted(mvs.items()))
        print(u"块角%s (出现于%d个失败铺法): %s" % (key, tot, items))
    print()
    # 找无解铺法详情
    if n_bad_tilings:
        print(u"=== 完全无解的铺法示例 (前3个) ===")
        shown = 0
        for t in co_fail:
            good, feas = enumerate_joint(t, n, Cn1)
            if not good and shown < 3:
                shown += 1
                print(u"铺法块角: %s" % u"; ".join(
                    u"%s" % (tuple(sorted(blk)),) for _, _, blk in find_stuck_pairs(t, n)))
        # 无解铺法的卡死块位置聚合
        agg2 = defaultdict(int)
        for t in co_fail:
            good, feas = enumerate_joint(t, n, Cn1)
            if not good:
                for _, _, blk in find_stuck_pairs(t, n):
                    agg2[tuple(sorted(blk))] += 1
        print(u"无解铺法的卡死块分布: %s" % dict(sorted(agg2.items())))


if __name__ == "__main__":
    main()
