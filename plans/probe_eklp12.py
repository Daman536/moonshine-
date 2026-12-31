# -*- coding: utf-8 -*-
"""
probe_eklp12.py -- 穷举 颜色对->方向 的全部 4!=24 种指派，
找出能通过 n=1->2, 2->3, 3->4 全部检验的规则。

框架：每张骨牌按其颜色对的无序对的规则方向平移一格；
     平移后不全在 AD(n+1) 内 -> 删除；重叠 -> 非法；
     洞必须恰有唯一一种切成 (n+1) 个 2x2 方块的方法；
     每块 2 种补法；全局覆盖 + 单射。
"""

import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_aztec_figs import aztec_cells

# 骨牌只能正交相邻；规则位移才是对角方向
ORTHO = ((1, 0), (-1, 0), (0, 1), (0, -1))
DIRS4 = ((1, 1), (1, -1), (-1, 1), (-1, -1))
# 4 个无序颜色对
P0 = frozenset([(0, 0), (0, 1)])   # 竖，左格 x 偶
P1 = frozenset([(0, 0), (1, 0)])   # 横，下格 y 偶
P2 = frozenset([(1, 0), (1, 1)])   # 竖，左格 x 奇
P3 = frozenset([(0, 1), (1, 1)])   # 横，下格 y 奇
PAIRS = [P0, P1, P2, P3]
DNAMES = {(1, 1): "NE", (1, -1): "SE", (-1, 1): "NW", (-1, -1): "SW"}


def all_tilings(cells):
    cells = frozenset(cells)
    out = []
    def rec(rem, acc):
        if not rem:
            out.append(frozenset(acc))
            return
        c = min(rem)
        for di, dj in ORTHO:
            nb = (c[0] + di, c[1] + dj)
            if nb in rem:
                rec(rem - {c, nb}, acc + [frozenset((c, nb))])
    rec(cells, [])
    return out


def exact_cover_2x2(cells):
    cells = frozenset(cells)
    blocks = []
    for (i, j) in cells:
        blk = frozenset({(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)})
        if blk <= cells:
            blocks.append(blk)
    sols = []
    def rec(rem, acc):
        if not rem:
            sols.append(tuple(acc))
            return
        c = min(rem)
        for blk in blocks:
            if c in blk and blk <= rem:
                rec(rem - blk, acc + [blk])
    rec(cells, [])
    return sols


def fill_tilings(blocks):
    opts = []
    for blk in blocks:
        xs = sorted({p[0] for p in blk})
        ys = sorted({p[1] for p in blk})
        h = (frozenset(((xs[0], ys[0]), (xs[1], ys[0]))),
             frozenset(((xs[0], ys[1]), (xs[1], ys[1]))))
        v = (frozenset(((xs[0], ys[0]), (xs[0], ys[1]))),
             frozenset(((xs[1], ys[0]), (xs[1], ys[1]))))
        opts.append((h, v))
    out = []
    for choice in itertools.product(*opts):
        out.append(frozenset(itertools.chain(*choice)))
    return out


def test_rule(rule, max_n=3, verbose_fail=False):
    """rule: dict 颜色对->位移。返回 (通过的最高n, 失败原因)。"""
    for n in range(1, max_n + 1):
        Cn = frozenset(aztec_cells(n))
        Cn1 = frozenset(aztec_cells(n + 1))
        Tn = all_tilings(Cn)
        Tn1 = all_tilings(Cn1)
        produced = {}
        for T in Tn:
            kept = []
            covered = set()
            for d in T:
                a, b = tuple(d)
                pair = frozenset([(a[0] % 2, a[1] % 2), (b[0] % 2, b[1] % 2)])
                mv = rule[pair]
                nd = frozenset(((a[0] + mv[0], a[1] + mv[1]),
                                (b[0] + mv[0], b[1] + mv[1])))
                if not nd <= Cn1:
                    continue
                if nd & covered:
                    return n - 1, "重叠"
                kept.append(nd)
                covered |= set(nd)
            holes = set(Cn1) - covered
            sols = exact_cover_2x2(holes)
            good = [s for s in sols if len(s) == n + 1]
            if len(good) != 1:
                return n - 1, "洞切法数=%d" % len(good)
            for ft in fill_tilings(good[0]):
                full = frozenset(kept) | ft
                produced[full] = produced.get(full, 0) + 1
        if set(produced) != set(Tn1):
            return n - 1, "覆盖不全 %d/%d" % (len(produced), len(Tn1))
        mult = {}
        for v in produced.values():
            mult[v] = mult.get(v, 0) + 1
        if mult != {1: len(Tn1)}:
            return n - 1, "重数非1"
    return max_n, "全部通过"


def main():
    survivors = []
    for perm in itertools.permutations(DIRS4):
        rule = dict(zip(PAIRS, perm))
        ok, why = test_rule(rule, max_n=3)
        desc = ", ".join("%s:%s" % ("".join(map(str, sorted(p))), DNAMES[m])
                         for p, m in zip(PAIRS, perm))
        if ok == 3:
            survivors.append((rule, desc))
            print("通过: %s" % desc)
        else:
            print("  失败(到n=%d, %s): %s" % (ok, why, desc))
    print()
    print("幸存规则数:", len(survivors))
    if survivors:
        # 对幸存者测 n=4->5
        for rule, desc in survivors:
            ok, why = test_rule(rule, max_n=4)
            print("n=4->5 检验 %s: n=%d, %s" % (desc, ok, why))


if __name__ == "__main__":
    main()
