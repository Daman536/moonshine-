# -*- coding: utf-8 -*-
"""
probe_ring.py -- 严格检验：n=2 外圈 8 格，横放/竖放到底合不合法。

关键问题（用户提出）：
  外圈 8 格被切成 2 个 2x2 方块，
  每个方块"横放"或"竖放"真的都合法吗？
  会不会横放时骨牌跨出了外圈、或者和中心打架？

本脚本做三件事：
  1. 打印 n=2 外圈 8 格的真实坐标和形状
  2. 对每个 2x2 方块，枚举横放/竖放，检查每块骨牌是否完全落在外圈内
  3. 把"中心固定为某种铺法"后，穷举外圈所有合法补法，
     看是否恰好 4 种，并打印这 4 种长什么样
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_aztec_figs import aztec_cells

C1 = set(aztec_cells(1))
C2 = set(aztec_cells(2))
CORE = set(C1)
RING = C2 - CORE


def show(cells, title):
    print(title)
    ys = sorted({j for (i, j) in cells})
    xs = sorted({i for (i, j) in cells})
    for j in reversed(ys):
        row = ""
        for i in range(min(xs) - 1, max(xs) + 2):
            row += " ##" if (i, j) in cells else " .."
        print("   y=%2d %s" % (j, row))
    print("        " + "".join("%3d" % i for i in range(min(xs) - 1, max(xs) + 2)))
    print()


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


def main():
    print("=" * 72)
    show(C2, "n=2 全部 12 格：")
    show(CORE, "中心 4 格（= n=1 原位置）：")
    show(RING, "外圈 8 格（= n=2 减中心）：")
    print("外圈 8 格坐标:", sorted(RING))
    print()

    # ---------- 检验 1：外圈 8 格自己能不能被铺满 ----------
    print("=" * 72)
    print("检验 1：外圈 8 格单独能不能被多米诺铺满？")
    ring_tilings = all_tilings(RING)
    print("  外圈单独铺法数 =", len(ring_tilings))
    for k, t in enumerate(ring_tilings):
        print("    铺法 %d: %s" % (k + 1, sorted(tuple(sorted(d)) for d in t)))
    print()

    # ---------- 检验 2：两个 2x2 方块，横/竖是否都合法 ----------
    print("=" * 72)
    print("检验 2：把外圈切成 2 个 2x2 方块，横放/竖放是否都落在外圈内？")
    BLOCK_L = {(-2, -1), (-2, 0), (-1, -1), (-1, 0)}
    BLOCK_R = {(0, -1), (0, 0), (1, -1), (1, 0)}
    print("  左块:", sorted(BLOCK_L), " 是外圈子集?", BLOCK_L <= RING)
    print("  右块:", sorted(BLOCK_R), " 是外圈子集?", BLOCK_R <= RING)
    print("  左块 ∪ 右块 == 外圈?", (BLOCK_L | BLOCK_R) == RING)
    print("  左块 ∩ 右块 == 空?", (BLOCK_L & BLOCK_R) == set())
    print()

    for name, blk in (("左块", BLOCK_L), ("右块", BLOCK_R)):
        xs = sorted({p[0] for p in blk})
        ys = sorted({p[1] for p in blk})
        print("  --- %s %s ---" % (name, sorted(blk)))
        # 横放：两行各一块
        h = [frozenset(((xs[0], ys[0]), (xs[1], ys[0]))),
             frozenset(((xs[0], ys[1]), (xs[1], ys[1])))]
        # 竖放：两列各一块
        v = [frozenset(((xs[0], ys[0]), (xs[0], ys[1]))),
             frozenset(((xs[1], ys[0]), (xs[1], ys[1])))]
        for label, t in (("横放", h), ("竖放", v)):
            ok = all(d <= RING for d in t)
            cover = set()
            for d in t:
                cover |= set(d)
            print("    %s: %s" % (label, sorted(tuple(sorted(d)) for d in t)))
            print("      每块都在外圈内? %s   恰好铺满本块? %s" % (ok, cover == blk))
        print()

    # ---------- 检验 3：中心固定，外圈合法补法数 ----------
    print("=" * 72)
    print("检验 3：中心固定为 n=1 的某种铺法，外圈有多少种合法补法？")
    core_tilings = all_tilings(CORE)
    print("  中心铺法数 =", len(core_tilings))
    for ci, ct in enumerate(core_tilings):
        print("  中心铺法 %d: %s" % (ci + 1, sorted(tuple(sorted(d)) for d in ct)))
        # 外圈补法 = 外圈单独铺法（因为中心已占，外圈只需自己铺满）
        print("    外圈补法数 =", len(ring_tilings))
        for k, rt in enumerate(ring_tilings):
            full = frozenset(ct) | frozenset(rt)
            # 验证 full 是 n=2 的合法铺法
            cover = set()
            for d in full:
                cover |= set(d)
            legal = (cover == C2) and all(d <= C2 for d in full)
            print("      补法 %d: %s   合法? %s" %
                  (k + 1, sorted(tuple(sorted(d)) for d in rt), legal))
    print()

    # ---------- 结论 ----------
    print("=" * 72)
    print("结论")
    print("  外圈单独铺法数 = %d" % len(ring_tilings))
    print("  中心铺法数 = %d" % len(core_tilings))
    print("  组合数 = %d x %d = %d" % (len(core_tilings), len(ring_tilings),
                                       len(core_tilings) * len(ring_tilings)))
    print("  n=2 实际铺法数 = %d" % len(all_tilings(C2)))
    print()
    print("  注意：如果 外圈铺法数 != 2^2 = 4，说明'每个 2x2 方块 2 选 1'的说法有问题。")


if __name__ == "__main__":
    main()
