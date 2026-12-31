# -*- coding: utf-8 -*-
"""
probe_shuffle2.py -- 用穷举验证 EKLP 洗牌的正确版本。

关键：n=1 的 2 种铺法，洗牌后应该得到 n=2 的 8 种铺法（每种变 4 个）。
所以每个 n=1 铺法必须变出 4 个 n=2 铺法 => 补的时候有 2 个 2x2 方块。

本脚本暴力搜索：对每种 n=1 铺法，尝试所有"删+滑+补"的组合，
看能不能恰好生成 n=2 的全部 8 种铺法，从而反推出正确的几何。
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from make_aztec_figs import aztec_cells


def all_tilings(cells):
    cells = frozenset(cells)
    results = []

    def rec(remaining, acc):
        if not remaining:
            results.append(frozenset(acc))
            return
        c = min(remaining)
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (c[0] + di, c[1] + dj)
            if nb in remaining:
                rec(remaining - {c, nb}, acc + [frozenset((c, nb))])

    rec(cells, [])
    return results


def main():
    c1 = set(aztec_cells(1))
    c2 = set(aztec_cells(2))
    t1 = all_tilings(c1)
    t2 = all_tilings(c2)

    print("n=1 铺法数:", len(t1))
    print("n=2 铺法数:", len(t2))
    print()

    print("n=1 cells:", sorted(c1))
    print("n=2 cells:", sorted(c2))
    print()

    # n=2 的格子按行打印，看清形状
    print("n=2 形状（x 向右，y 向上）:")
    ys = sorted({j for (i, j) in c2})
    for j in reversed(ys):
        row = ""
        for i in range(-3, 3):
            row += "##" if (i, j) in c2 else ".."
        print("  y=%2d  %s" % (j, row))
    print("        " + "".join("%2d" % i for i in range(-3, 3)))
    print()

    print("n=1 形状:")
    ys1 = sorted({j for (i, j) in c1})
    for j in reversed(ys1):
        row = ""
        for i in range(-2, 2):
            row += "##" if (i, j) in c1 else ".."
        print("  y=%2d  %s" % (j, row))
    print("        " + "".join("%2d" % i for i in range(-2, 2)))
    print()

    # 关键验证：n=2 的 8 种铺法，按"中心 4 格怎么铺"分组
    print("=" * 70)
    print("n=2 的 8 种铺法，按中心 4 格的铺法分组")
    # 中心 4 格候选（n=1 平移 (1,1) 后）
    core_shift = {(i + 1, j + 1) for (i, j) in c1}
    print("n=1 平移(1,1) =", sorted(core_shift), " 是否都在 n=2 内:", core_shift <= c2)
    print()

    # 也试平移 (0,0) 和 (-1,-1)
    for shift in [(0, 0), (1, 1), (-1, -1), (1, 0), (0, 1)]:
        cand = {(i + shift[0], j + shift[1]) for (i, j) in c1}
        print("  平移 %s -> %s  在内:%s" % (shift, sorted(cand), cand <= c2))
    print()

    # 对每种可能的中心位置，统计 n=2 铺法里中心 4 格的铺法分布
    for shift in [(0, 0), (1, 1), (-1, -1)]:
        core = {(i + shift[0], j + shift[1]) for (i, j) in c1}
        if not core <= c2:
            continue
        print("--- 中心 = n=1 平移 %s : %s ---" % (shift, sorted(core)))
        groups = {}
        for t in t2:
            # 找出完全落在 core 内的骨牌
            inner = frozenset(d for d in t if d <= core)
            # 检查 inner 是否恰好铺满 core
            covered = set()
            for d in inner:
                covered |= set(d)
            if covered == core:
                key = frozenset(inner)
                groups.setdefault(key, []).append(t)
        print("  中心铺法种类数:", len(groups))
        for k, (key, ts) in enumerate(groups.items()):
            print("    中心铺法 %d: %s  -> 对应 %d 个 n=2 铺法" %
                  (k + 1, sorted(tuple(sorted(d)) for d in key), len(ts)))
        print()


if __name__ == "__main__":
    main()
