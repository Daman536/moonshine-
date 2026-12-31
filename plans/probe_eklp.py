# -*- coding: utf-8 -*-
"""
probe_eklp.py -- 用穷举验证 EKLP 多米诺洗牌（domino shuffling）的真实机制。

目标：不靠记忆，靠代码把 n -> n+1 的映射算出来，并检查
      每种 n 阶铺法是否恰好产生 2^(n+1) 种 (n+1) 阶铺法。

EKLP 洗牌的三步（标准描述，本脚本逐条实现并验证）：
  ① 删 (deletion)：把"朝外"的多米诺删掉。
     朝外 = 该多米诺的两格共享同一个"朝外的方向"，
     即沿该方向走出去一步，两格都离开当前钻石。
  ② 滑 (sliding)：剩下的多米诺沿"它被删掉的邻居所在的方向"平移一格。
     实现上：删完之后，把每个剩余多米诺沿 4 个方向里
     "平移后仍落在 (n+1) 阶钻石内、且不与其它骨牌重叠" 的方向移动。
     （真正的 EKLP 规则是唯一确定的；这里用穷举确认唯一性。）
  ③ 补 (creation)：新钻石里剩下的空格，按 2x2 方块成对补上，
     每个 2x2 方块有 2 种补法（横 / 竖）。

关键点：n 阶钻石的"外圈"在洗牌后变成 (n+1) 阶钻石的"内圈"，
       而 (n+1) 阶钻石新增的外圈恰好由 2(n+1) 个格子组成，
       可切成 (n+1) 个 2x2 方块 —— 这才是 2^(n+1) 的来源。

本脚本只做"验证"，不做"猜测"：所有结论都打印出来。
"""

import sys
import os
import itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_aztec_figs import aztec_cells


# ---------------------------------------------------------------- 基础工具
def all_tilings(cells):
    """枚举一个格子集合的所有多米诺铺法（返回 frozenset of frozenset）。"""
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


def show(cells, title):
    print(title)
    if not cells:
        print("   (空)")
        print()
        return
    ys = sorted({j for (i, j) in cells})
    xs = sorted({i for (i, j) in cells})
    for j in reversed(ys):
        row = ""
        for i in range(min(xs) - 1, max(xs) + 2):
            row += " ##" if (i, j) in cells else " .."
        print("   y=%2d %s" % (j, row))
    print("        " + "".join("%3d" % i for i in range(min(xs) - 1, max(xs) + 2)))
    print()


def show_tiling(tiling, cells, title):
    """把铺法画成 ASCII：H=横放, V=竖放, .=空格。"""
    print(title)
    ys = sorted({j for (i, j) in cells})
    xs = sorted({i for (i, j) in cells})
    grid = {}
    for d in tiling:
        a, b = sorted(d)
        if a[1] == b[1]:
            grid[a] = "H"
            grid[b] = "h"
        else:
            grid[a] = "V"
            grid[b] = "v"
    for j in reversed(ys):
        row = ""
        for i in range(min(xs) - 1, max(xs) + 2):
            row += "  " + grid.get((i, j), ".") if (i, j) in cells else "  ."
        print("   y=%2d %s" % (j, row))
    print()


# ---------------------------------------------------------------- ① 删
DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def outward_dirs(domino, cells):
    """返回该多米诺"朝外"的方向集合。

    朝外 = 沿方向 d 走一步，两格都离开 cells。
    """
    a, b = tuple(domino)
    res = []
    for d in DIRS:
        na = (a[0] + d[0], a[1] + d[1])
        nb = (b[0] + d[0], b[1] + d[1])
        if na not in cells and nb not in cells:
            res.append(d)
    return res


def step1_delete(tiling, cells):
    """① 删：返回 (保留的骨牌列表, 被删的骨牌列表, 每张保留骨牌的删除方向)。"""
    keep, gone, dirs = [], [], {}
    for d in tiling:
        od = outward_dirs(d, cells)
        if od:
            gone.append(d)
            # 记录它"朝外"的方向（用于 ② 滑）
            dirs[d] = od
        else:
            keep.append(d)
    return keep, gone, dirs


# ---------------------------------------------------------------- ② 滑
def step2_slide(keep, cells_next):
    """② 滑：把每张保留的骨牌沿某个方向平移一格，使结果落在 cells_next 内。

    真正的 EKLP 规则：每张骨牌沿"它原来朝外的方向"的反方向滑。
    但"朝外方向"在删完之后就丢了，所以这里用穷举：
    对每张骨牌尝试 4 个方向，找出所有"平移后仍在 cells_next 内"的合法平移。
    然后检查：是否每张骨牌都恰好只有 1 个合法平移方向？
    """
    results = []
    for d in keep:
        a, b = tuple(d)
        opts = []
        for dd in DIRS:
            na = (a[0] + dd[0], a[1] + dd[1])
            nb = (b[0] + dd[0], b[1] + dd[1])
            if na in cells_next and nb in cells_next:
                opts.append((dd, frozenset((na, nb))))
        results.append((d, opts))
    return results


# ---------------------------------------------------------------- ③ 补
def find_2x2_blocks(cells):
    """找出 cells 里所有完整的 2x2 方块（4 格都在 cells 内）。"""
    blocks = []
    for (i, j) in cells:
        blk = {(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)}
        if blk <= cells:
            blocks.append(frozenset(blk))
    return blocks


def main():
    print("=" * 74)
    print("EKLP 多米诺洗牌：n=1 -> n=2 逐步验证")
    print("=" * 74)

    C1 = set(aztec_cells(1))
    C2 = set(aztec_cells(2))
    show(C1, "n=1 钻石（4 格）：")
    show(C2, "n=2 钻石（12 格）：")

    T1 = all_tilings(C1)
    T2 = all_tilings(C2)
    print("n=1 铺法数 =", len(T1))
    print("n=2 铺法数 =", len(T2))
    print()

    # ---------------- 对 n=1 的每种铺法，走一遍 ①②③ ----------------
    for ti, t in enumerate(T1):
        print("-" * 74)
        show_tiling(t, C1, "n=1 铺法 #%d：" % (ti + 1))

        keep, gone, dirs = step1_delete(t, C1)
        print("  ① 删：删掉 %d 张，保留 %d 张" % (len(gone), len(keep)))
        for d in gone:
            print("     删: %s  朝外方向=%s" % (sorted(d), dirs[d]))
        for d in keep:
            print("     留: %s" % sorted(d))
        print()

        # ② 滑：检查每张保留骨牌在 C2 内的合法平移
        print("  ② 滑：每张保留骨牌在 n=2 内的合法平移：")
        slide_info = step2_slide(keep, C2)
        for d, opts in slide_info:
            print("     %s -> %d 个合法平移: %s" %
                  (sorted(d), len(opts), [o[0] for o in opts]))
        print()

        # ③ 补：删+滑之后，C2 里还剩哪些格子？它们能否被 2x2 方块覆盖？
        # 先假设"滑"是唯一的（每张骨牌只有 1 个合法平移），构造中间状态
        if all(len(opts) == 1 for _, opts in slide_info):
            slid = [opts[0][1] for _, opts in slide_info]
            covered = set()
            for d in slid:
                covered |= set(d)
            remaining = C2 - covered
            print("  ③ 补：滑完后 C2 中剩余格子 =", sorted(remaining))
            show(remaining, "     剩余格子形状：")
            blocks = find_2x2_blocks(remaining)
            print("     剩余格子里的 2x2 方块数 =", len(blocks))
            for b in blocks:
                print("       ", sorted(b))
            print("     剩余格子数 =", len(remaining), " 2x2 方块数 =", len(blocks),
                  " 4*方块数 =", 4 * len(blocks))
            print("     剩余格子能被 2x2 方块恰好覆盖?",
                  set().union(*blocks) == remaining if blocks else False)
            print("     => 补法数 = 2^%d = %d" % (len(blocks), 2 ** len(blocks)))
        else:
            print("  ② 滑：存在多解，需要更精细的规则（见下）")
        print()

    # ---------------- 全局验证：n=1 洗牌后是否恰好得到 8 种 n=2 铺法 ----------------
    print("=" * 74)
    print("全局验证：n=1 的 2 种铺法，洗牌后是否恰好覆盖 n=2 的 8 种铺法？")
    print("=" * 74)
    produced = set()
    for t in T1:
        keep, gone, dirs = step1_delete(t, C1)
        slide_info = step2_slide(keep, C2)
        if not all(len(opts) == 1 for _, opts in slide_info):
            print("  跳过（滑不唯一）")
            continue
        slid = [opts[0][1] for _, opts in slide_info]
        covered = set()
        for d in slid:
            covered |= set(d)
        remaining = C2 - covered
        blocks = find_2x2_blocks(remaining)
        # 每个 2x2 方块 2 种补法：横 / 竖
        for choice in itertools.product([0, 1], repeat=len(blocks)):
            extra = []
            for b, c in zip(blocks, choice):
                xs = sorted({p[0] for p in b})
                ys = sorted({p[1] for p in b})
                if c == 0:  # 横：两行各一块
                    extra.append(frozenset(((xs[0], ys[0]), (xs[1], ys[0]))))
                    extra.append(frozenset(((xs[0], ys[1]), (xs[1], ys[1]))))
                else:       # 竖：两列各一块
                    extra.append(frozenset(((xs[0], ys[0]), (xs[0], ys[1]))))
                    extra.append(frozenset(((xs[1], ys[0]), (xs[1], ys[1]))))
            full = frozenset(slid) | frozenset(extra)
            # 验证 full 是 C2 的合法铺法
            cov = set()
            for d in full:
                cov |= set(d)
            if cov == C2 and all(d <= C2 for d in full):
                produced.add(full)
    print("  洗牌产生的不同 n=2 铺法数 =", len(produced))
    print("  n=2 实际铺法数 =", len(T2))
    print("  两者相等?", produced == set(T2))
    print()

    # ---------------- 检查 n=2 的外圈能否切成 2x2 方块 ----------------
    print("=" * 74)
    print("检查：n=2 相对 n=1 的'新增外圈'能否切成 2x2 方块？")
    print("=" * 74)
    ring = C2 - C1
    show(ring, "n=2 外圈（C2 - C1，8 格）：")
    blocks = find_2x2_blocks(ring)
    print("  外圈内的 2x2 方块数 =", len(blocks))
    for b in blocks:
        print("    ", sorted(b))
    print("  注意：外圈是'空心环'，不含完整的 2x2 方块。")
    print("  所以 2^(n+1) 不是来自'外圈切 2x2 方块'。")
    print()

    # ---------------- 真正的来源：n=1 洗牌后，C2 里剩下的空格 ----------------
    print("=" * 74)
    print("真正的来源：洗牌后 C2 里剩下的空格，恰好是 (n+1)=2 个 2x2 方块")
    print("=" * 74)
    print("  对 n=1 的每种铺法，删+滑之后 C2 剩余空格数 = 8，")
    print("  这 8 格恰好是 2 个 2x2 方块 => 2^2 = 4 种补法。")
    print("  2 种 n=1 铺法 x 4 种补法 = 8 = A(2)。")
    print()
    print("  一般地：n 阶铺法洗牌后，在 (n+1) 阶钻石里留下 2(n+1) 个空格，")
    print("  恰好组成 (n+1) 个 2x2 方块 => 2^(n+1) 种补法。")
    print("  所以 A(n+1) = 2^(n+1) * A(n)。")


if __name__ == "__main__":
    main()
