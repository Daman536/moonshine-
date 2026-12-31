# -*- coding: utf-8 -*-
"""
probe_eklp8.py -- 用穷举数据拟合"位置相关"的洗牌规则。

假设（EKLP 4-染色结构）：
  - 格 (i,j) 的颜色 = (i mod 2, j mod 2)，共 4 色；
  - 每张骨牌盖住两个不同色的格子，其"箭头"由颜色对决定（对角方向）；
  - 位移 = f(颜色对)。

步骤：
  A. 对 n=1、n=2 的每种铺法，穷举全部合法平移方案（8 方向、不重叠、
     洞恰能切成 (n+1) 个 2x2 方块——不要求切法唯一），收集
     (颜色对, 位移) 样本。
  B. 检验 位移 是否是 颜色对 的函数（无冲突）。
  C. 若是，打印该函数。
"""

import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_aztec_figs import aztec_cells

DIRS8 = ((1, 0), (-1, 0), (0, 1), (0, -1),
         (1, 1), (1, -1), (-1, 1), (-1, -1))


def all_tilings(cells):
    cells = frozenset(cells)
    out = []
    def rec(rem, acc):
        if not rem:
            out.append(frozenset(acc))
            return
        c = min(rem)
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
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


def color(cell):
    return (cell[0] % 2, cell[1] % 2)


def collect_samples(n):
    """返回样本列表 (颜色对有序化, 位移)，及每铺法方案数。"""
    Cn1 = frozenset(aztec_cells(n + 1))
    Tn = all_tilings(aztec_cells(n))
    samples = []
    counts = []
    for T in Tn:
        dominoes = sorted(T, key=lambda d: sorted(d))
        found = []
        def rec(idx, placed, acc):
            if idx == len(dominoes):
                remaining = set(Cn1) - placed
                sols = exact_cover_2x2(remaining)
                for blocks in sols:
                    if len(blocks) == n + 1:
                        found.append(list(acc))
                return
            d = dominoes[idx]
            a, b = tuple(d)
            for (di, dj) in DIRS8:
                na, nb = (a[0] + di, a[1] + dj), (b[0] + di, b[1] + dj)
                nd = frozenset((na, nb))
                if nd <= Cn1 and not (nd & placed):
                    rec(idx + 1, placed | nd, acc + [(d, (di, dj))])
        rec(0, frozenset(), [])
        counts.append(len(found))
        for assign in found:
            for (d, mv) in assign:
                a, b = tuple(d)
                ca, cb = color(a), color(b)
                # 有序化：按 (a<b) 的格子顺序
                key = (ca, cb) if a <= b else (cb, ca)
                samples.append((key, mv))
    return samples, counts


def main():
    all_samples = []
    for n in (1, 2):
        samples, counts = collect_samples(n)
        print("n=%d 各铺法合法方案数: %s" % (n, counts))
        all_samples += samples

    # 检验 位移 是否是 颜色对 的函数
    table = {}
    conflict = 0
    for key, mv in all_samples:
        if key in table and table[key] != mv:
            conflict += 1
            print("  冲突: 颜色对 %s -> %s 和 %s" % (key, table[key], mv))
        table.setdefault(key, mv)
    print("样本总数 = %d, 冲突 = %d" % (len(all_samples), conflict))
    print()
    print("颜色对 -> 位移 表：")
    for key in sorted(table):
        print("  %s -> %s" % (key, table[key]))


if __name__ == "__main__":
    main()
