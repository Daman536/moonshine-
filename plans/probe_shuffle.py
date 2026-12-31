# -*- coding: utf-8 -*-
"""
probe_shuffle.py -- 用代码把 n=1 -> n=2 的洗牌过程算出来，不靠记忆。

输出：
  1. n=1 / n=2 的格子集合
  2. n=1 的所有铺法
  3. 每种铺法里，哪些骨牌是"朝外"的（会被删）
  4. 删完之后剩下什么
  5. 滑完之后落在 n=2 的哪些格子上
  6. n=2 里哪些格子是"新空出来的"（需要补）
  7. 这些空格子能切成几个 2x2 方块
"""

import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from make_aztec_figs import aztec_cells


def all_tilings(cells):
    """枚举一个格子集合的所有多米诺铺法。"""
    cells = frozenset(cells)
    results = []

    def rec(remaining, acc):
        if not remaining:
            results.append(list(acc))
            return
        # 取一个格子
        c = min(remaining)
        for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (c[0] + di, c[1] + dj)
            if nb in remaining:
                rec(remaining - {c, nb}, acc + [(c, nb)])

    rec(cells, [])
    return results


def is_outward(domino, cells):
    """判断一块骨牌是否"朝外"。

    朝外 = 这块骨牌垂直于边界，且两个格子都在边界层上。
    简化判定：骨牌的两个格子，各自都有一个"朝外"的空邻居，
    且这两个空邻居方向相同。
    """
    (a, b) = domino
    dirs = ((1, 0), (-1, 0), (0, 1), (0, -1))
    a_out = [d for d in dirs if (a[0] + d[0], a[1] + d[1]) not in cells]
    b_out = [d for d in dirs if (b[0] + d[0], b[1] + d[1]) not in cells]
    common = set(a_out) & set(b_out)
    return len(common) > 0, common


def main():
    n1, n2 = 1, 2
    c1 = set(aztec_cells(n1))
    c2 = set(aztec_cells(n2))

    print("=" * 70)
    print("n=1 cells (%d):" % len(c1), sorted(c1))
    print("n=2 cells (%d):" % len(c2), sorted(c2))
    print()

    tilings1 = all_tilings(c1)
    print("n=1 铺法数:", len(tilings1))
    for k, t in enumerate(tilings1):
        print("  铺法 %d: %s" % (k + 1, t))
    print()

    print("=" * 70)
    print("逐铺法分析：哪些骨牌朝外")
    for k, t in enumerate(tilings1):
        print("\n--- 铺法 %d ---" % (k + 1))
        kept = []
        removed = []
        for d in t:
            out, dirs = is_outward(d, c1)
            if out:
                removed.append((d, dirs))
                print("  删 %s  朝外方向 %s" % (d, dirs))
            else:
                kept.append(d)
                print("  留 %s" % (d,))
        print("  删掉 %d 块，留下 %d 块" % (len(removed), len(kept)))
        print("  删完后剩余格子:", sorted(set(sum([list(x) for x in kept], []))))

    print()
    print("=" * 70)
    print("n=2 的中心 4 格（n=1 滑过去的位置）")
    # 滑：整体往 ↗ 平移 (1,1)
    core = {(i + 1, j + 1) for (i, j) in c1}
    print("  n=1 平移 (1,1) 后 =", sorted(core))
    print("  这些格子都在 n=2 里吗?", core <= c2)
    print()

    print("=" * 70)
    print("n=2 里不属于中心的格子（= 需要补的格子）")
    new_cells = c2 - core
    print("  数量:", len(new_cells))
    print("  列表:", sorted(new_cells))
    print()

    print("=" * 70)
    print("这些新格子能切成几个 2x2 方块？")
    # 尝试用 2x2 方块覆盖 new_cells
    remaining = set(new_cells)
    blocks = []
    while remaining:
        # 找一个格子，尝试以它为左下角组成 2x2
        found = False
        for (i, j) in sorted(remaining):
            blk = {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)}
            if blk <= remaining:
                blocks.append(blk)
                remaining -= blk
                found = True
                break
        if not found:
            print("  !! 无法继续切分，剩余:", sorted(remaining))
            break
    print("  切成 %d 个 2x2 方块:" % len(blocks))
    for b in blocks:
        print("    ", sorted(b))
    print()

    print("=" * 70)
    print("结论")
    print("  n=1 铺法数 = %d" % len(tilings1))
    print("  n=2 需要补的格子数 = %d" % len(new_cells))
    print("  切成 2x2 方块数 = %d" % len(blocks))
    print("  如果每个方块 2 选 1，补法数 = 2^%d = %d" % (len(blocks), 2 ** len(blocks)))
    print("  预期 A(2) = A(1) * 2^k = %d * %d = %d" %
          (len(tilings1), 2 ** len(blocks), len(tilings1) * 2 ** len(blocks)))


if __name__ == "__main__":
    main()
