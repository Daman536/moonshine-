# -*- coding: utf-8 -*-
"""
probe_eklp17: 允许删除的强制动作枚举 -> 收集 (有序颜色对, 动作) 样本.

框架:
  - 每个骨牌: 平移一格 (8 邻域) 或不动; 平移后若出 AD(n+1) 则该骨牌被删除
    (即动作是 "滑出并删除", 目的地无所谓, 只要出界);
  - 留下的骨牌必须全部在 AD(n+1) 内且互不重叠;
  - 洞必须恰有唯一剖分为不交 2x2 块 (块数任意);
  - 每块 2 种填法; 全局: 铺法 x 填法 -> AD(n+1) 铺法 必须是双射.

输出: 每个 n 的每个铺法的合法动作组合数, 以及 (有序对, 动作) 样本与冲突统计.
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


MOVES = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1),
         (1, 1), (1, -1), (-1, 1), (-1, -1))


def opair(d):
    a, b = sorted(d)
    if (a[0] + a[1]) % 2 == 0:
        blk, wht = a, b
    else:
        blk, wht = b, a
    return (blk[0] % 2) * 2 + (blk[1] % 2), (wht[0] % 2) * 2 + (wht[1] % 2)


def collect(n):
    Tn = all_tilings(n)
    Tn1 = all_tilings(n + 1)
    Cn1 = set(cells2(n + 1))
    samples = []          # (tiling_idx, {opair: action})
    conflicts = 0
    forced_counts = []
    for ti, t in enumerate(Tn):
        doms = sorted(t, key=sorted)
        sol_acts = []

        def rec(idx, kept, acts, covered):
            if idx == len(doms):
                holes = Cn1 - covered
                sols = exact_cover_2x2(holes)
                if len(sols) == 1:
                    sol_acts.append(dict(acts))
                return
            d = doms[idx]
            p = opair(d)
            a, b = sorted(d)
            for mv in MOVES:
                na = (a[0] + mv[0], a[1] + mv[1])
                nb = (b[0] + mv[0], b[1] + mv[1])
                if na in Cn1 and nb in Cn1:
                    nd = frozenset((na, nb))
                    if nd & covered:
                        continue
                    na2 = dict(acts)
                    na2[p] = mv
                    rec(idx + 1, kept + [nd], na2, covered | set(nd))
                else:
                    # 删除: 滑出界. 但动作必须一致: 若 (0,0) 则不能出界
                    if mv == (0, 0):
                        continue
                    na2 = dict(acts)
                    na2[p] = mv
                    rec(idx + 1, kept, na2, covered)

        rec(0, [], {}, set())
        forced_counts.append(len(sol_acts))
        for acts in sol_acts:
            for p, mv in acts.items():
                samples.append((p, mv))
    # 冲突统计
    tbl = defaultdict(set)
    for p, mv in samples:
        tbl[p].add(mv)
    nconf = sum(1 for p in tbl if len(tbl[p]) > 1)
    print("n=%d: 铺法=%d 合法组合数=%s" % (n, len(Tn), forced_counts))
    print("  样本=%d 有序对数=%d 冲突对数=%d" % (len(samples), len(tbl), nconf))
    for p in sorted(tbl):
        print("  对%s -> %s" % (p, sorted(tbl[p])))
    return tbl


def main():
    for n in (1, 2):
        collect(n)
        print()


if __name__ == "__main__":
    main()
