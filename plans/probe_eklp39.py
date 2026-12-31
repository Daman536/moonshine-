# -*- coding: utf-8 -*-
r"""
probe_eklp39: n=4 卡死对 delta 规则精细化.

已知:
  - swap 规则(相位 n) 对自由 domino n=1..4 全部无碰撞无越界.
  - center-out delta n=1..3 全过; n=4 失败 48, 其中 44 可逐块自由选 delta 修复, 4 个无解.
  - probe_eklp37: 中心块在 48 个失败铺法中可行 delta = {(-1,1):28, (1,-1):28, (1,1):32}
    -> 单一位置规则无法覆盖全部 48.

本 probe:
  1) 对 n=4 每个铺法联合枚举每块 delta in {0,0},{±1,±1};
  2) 记录每个卡死块 (块角, 朝向 H/V, 黑格排布) 的可行 delta 集;
  3) 按 (块角, 朝向) 聚合, 看是否存在 (角,朝向)->delta 的规则覆盖全部;
  4) 对无解铺法: 找出像与卡死块冲突的自由 domino, 给它们 {swap,-swap} 二选一,
     联合枚举寻找合法组合, 打印成功组合的模式.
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


def orientation(pairs_i):
    (a, b) = sorted(pairs_i)
    return u"H" if a[0] == b[0] else u"V"


CANDS = [(0, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def enumerate_joint(t, n, Cn1, free_override=None):
    """联合枚举每块 delta. free_override: dict domino->mv 覆盖 swap.
    返回 (合法组合列表, 每块可行delta集)."""
    doms = sorted(t, key=sorted)
    pairs = find_stuck_pairs(t, n)
    stuck = set()
    for d1, d2, blk in pairs:
        stuck.add(d1)
        stuck.add(d2)
    free_moved = []
    for d in doms:
        if d in stuck:
            continue
        mv = swap_move(d, n)
        if free_override and d in free_override:
            mv = free_override[d]
        free_moved.append(move_domino(d, mv))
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

    def center_out_fn(blk):
        i0 = min(x[0] for x in blk)
        j0 = min(x[1] for x in blk)
        return (1 if i0 + 0.5 > 0 else -1, 1 if j0 + 0.5 > 0 else -1)

    # 聚合: (块角, 朝向) -> delta -> 计数; 以及 不可行计数
    agg = defaultdict(lambda: defaultdict(int))
    agg_tot = defaultdict(int)
    hopeless = []
    n_ok = 0
    for t in Tn:
        good, feas = enumerate_joint(t, n, Cn1)
        if good:
            n_ok += 1
        else:
            hopeless.append(t)
        for blk, mvs in feas.items():
            i0 = min(x[0] for x in blk)
            j0 = min(x[1] for x in blk)
            prs = [p for p in find_stuck_pairs(t, n) if p[2] == blk]
            ori = orientation(sorted(prs[0][0]) if False else prs[0][0])
            key = ((i0, j0), ori)
            agg_tot[key] += 1
            for mv in mvs:
                agg[key][mv] += 1

    print(u"n=4: 有合法组合的铺法=%d / %d, 无解=%d" % (n_ok, len(Tn), len(hopeless)))
    print()
    print(u"=== (块角, 朝向) -> 可行 delta 聚合 ===")
    for key in sorted(agg):
        mvs = agg[key]
        tot = agg_tot[key]
        items = u", ".join(u"%s:%d" % (mv, cnt) for mv, cnt in sorted(mvs.items()))
        print(u"%s %s (出现%d次): %s" % (key[0], key[1], tot, items))
    print()

    # 检查: 对每个 (角,朝向), 是否存在单一 delta 覆盖所有出现
    print(u"=== 单一 delta 可行性检查 ===")
    for key in sorted(agg):
        mvs = agg[key]
        tot = agg_tot[key]
        full = [mv for mv, cnt in mvs.items() if cnt == tot]
        print(u"%s %s: 全覆盖 delta = %s" % (key[0], key[1], full))
    print()

    # 无解铺法: 冲突自由 domino 给 {swap, -swap} 选项
    print(u"=== 无解铺法修复搜索 (冲突 domino 二选一) ===")
    for ti, t in enumerate(hopeless):
        pairs = find_stuck_pairs(t, n)
        stuck = set()
        for d1, d2, blk in pairs:
            stuck.add(d1)
            stuck.add(d2)
        blocks = [blk for _, _, blk in pairs]
        blkcells = set()
        for blk in blocks:
            blkcells |= set(blk)
        doms = sorted(t, key=sorted)
        conflict = []
        for d in doms:
            if d in stuck:
                continue
            im = move_domino(d, swap_move(d, n))
            if im & blkcells:
                conflict.append(d)
        print(u"无解铺法 #%d: 卡死块数=%d 冲突自由domino数=%d" % (ti, len(pairs), len(conflict)))
        for d in conflict:
            print(u"   %s 朝向%s mv=%s" % (sorted(d), orientation(d), swap_move(d, n)))
        # 枚举: 冲突 domino 各 {swap,-swap}, 块 delta 各 5 选
        found = []
        for flips in itertools.product((0, 1), repeat=len(conflict)):
            ov = {}
            for d, f in zip(conflict, flips):
                mv = swap_move(d, n)
                ov[d] = mv if f == 0 else (-mv[0], -mv[1])
            good, feas = enumerate_joint(t, n, Cn1, free_override=ov)
            if good:
                found.append((flips, good[0]))
                break
        if found:
            print(u"   修复: flips=%s delta=%s" % (found[0][0], found[0][1]))
        else:
            print(u"   二选一无法修复")
        print()


if __name__ == "__main__":
    main()
