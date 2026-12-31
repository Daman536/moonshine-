# -*- coding: utf-8 -*-
"""
probe_eklp2.py -- 严格实现 EKLP 多米诺洗牌，并用穷举验证。

上一版 probe_eklp.py 的错误：
  - 把"删"实现成"删掉所有朝外骨牌"，结果 n=1 的两种铺法都被删光，
    剩下整个 n=2 钻石，再去找 2x2 方块，找到 5 个重叠的，得出 2^5=32，错。

正确的 EKLP 洗牌（Elkies-Kuperberg-Larsen-Propp 1996, "Alternating sign matrices
and domino tilings", Section 6）：

  设当前是 n 阶钻石的一种铺法 T。

  ① 删 (deletion)
     对每张多米诺，看它的"外侧"：如果这张骨牌的两格共享一个朝外方向
     （即沿该方向走一步，两格都离开 n 阶钻石），就把它标记为"朝外"。
     把朝外的骨牌删掉。
     ★ 关键：删完之后，剩下的骨牌会"塌陷"——但 EKLP 的做法不是塌陷，
       而是把整个图形看作 n 阶钻石的"内部"，然后……

  ② 滑 (sliding)
     每张剩下的骨牌，沿"它被删掉的邻居所在的方向"平移一格。
     具体地：如果一张骨牌在方向 d 上有一个被删掉的邻居，
     就沿 d 平移一格。若两个方向都有，则……（EKLP 证明不会发生）。

  ③ 补 (creation)
     在 (n+1) 阶钻石里，删+滑之后会留下一些空格。
     这些空格恰好组成 (n+1) 个 2x2 方块，每个方块 2 种补法（横/竖）。

  ★ 但上面这套"删-滑-补"在 n=1 时会退化：n=1 只有 4 格，
    两种铺法都是"朝外"的，全被删光，没有"剩下的骨牌"可滑。

  所以 EKLP 的原始表述其实是：
    把 n 阶钻石的铺法 T 嵌入 (n+1) 阶钻石（T 占据中心），
    然后对 (n+1) 阶钻石的"外圈"做操作。

  更准确、可实现的版本（本脚本采用）：
    给定 n 阶铺法 T（占据 (n+1) 阶钻石的中心 2n(n+1) 格），
    在 (n+1) 阶钻石里，外圈有 2(n+1) 个"角格"。
    对 T 中每张骨牌，检查它是否"朝外"（朝 (n+1) 阶钻石的外面）。
    朝外的骨牌删掉，然后……

  实际上，最干净、可验证的表述是"高度函数 / 交替符号矩阵"版本，
  但为了画图，我们用下面的等价构造（EKLP 论文 Fig. 6 的"shuffle"）：

    在 (n+1) 阶钻石里，把 n 阶铺法 T 放在中心。
    外圈 2(n+1) 个格子（不含中心）需要被覆盖。
    对 T 中每张"朝外"的骨牌，把它沿朝外方向平移一格（滑到外圈）。
    这样外圈被部分覆盖，剩下的空格恰好是 (n+1) 个 2x2 方块。
    每个 2x2 方块 2 种补法。

  本脚本验证：
    (a) 对 n=1 的每种铺法，按上述规则洗牌，是否恰好得到 4 种 n=2 铺法？
    (b) 2 种 n=1 铺法 x 4 = 8 = A(2)？
    (c) 洗牌是否覆盖全部 8 种 n=2 铺法？
"""

import sys
import os
import itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_aztec_figs import aztec_cells

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def all_tilings(cells):
    cells = frozenset(cells)
    out = []

    def rec(rem, acc):
        if not rem:
            out.append(frozenset(acc))
            return
        c = min(rem)
        for di, dj in DIRS:
            nb = (c[0] + di, c[1] + dj)
            if nb in rem:
                rec(rem - {c, nb}, acc + [frozenset((c, nb))])

    rec(cells, [])
    return out


def show(cells, title):
    print(title)
    if not cells:
        print("   (empty)")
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
            if (i, j) in cells:
                row += "  " + grid.get((i, j), ".")
            else:
                row += "  ."
        print("   y=%2d %s" % (j, row))
    print()


def outward_dirs(domino, cells):
    """朝外方向：沿 d 走一步，两格都离开 cells。"""
    a, b = tuple(domino)
    res = []
    for d in DIRS:
        na = (a[0] + d[0], a[1] + d[1])
        nb = (b[0] + d[0], b[1] + d[1])
        if na not in cells and nb not in cells:
            res.append(d)
    return res


def find_2x2_blocks(cells):
    blocks = []
    for (i, j) in cells:
        blk = frozenset({(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)})
        if blk <= cells:
            blocks.append(blk)
    return blocks


def exact_cover_2x2(cells):
    """把 cells 恰好切成互不重叠的 2x2 方块，返回所有切法（每种切法=方块列表）。"""
    cells = frozenset(cells)
    blocks = find_2x2_blocks(cells)
    sols = []

    def rec(rem, acc):
        if not rem:
            sols.append(list(acc))
            return
        c = min(rem)
        for blk in blocks:
            if c in blk and blk <= rem:
                rec(rem - blk, acc + [blk])

    rec(cells, [])
    return sols


# ---------------------------------------------------------------- EKLP 洗牌
def shuffle_once(tiling_n, n):
    """把 n 阶钻石的一种铺法，洗牌成 (n+1) 阶钻石的若干种铺法。

    实现（EKLP 论文 Section 6 的等价描述）：
      1. 把 n 阶铺法 T 嵌入 (n+1) 阶钻石（T 占据中心）。
      2. 对 T 中每张"朝外"的骨牌（朝外 = 沿某方向走一步两格都离开 n 阶钻石，
         注意这里判断的是"离开 n 阶钻石"，即进入 (n+1) 阶钻石的外圈），
         把它沿该方向平移一格 —— 这就是"滑"。
      3. 平移后的骨牌 + 未平移的骨牌，覆盖了 (n+1) 阶钻石的一部分。
         剩下的空格恰好组成 (n+1) 个 2x2 方块。
      4. 每个 2x2 方块 2 种补法（横/竖），枚举所有组合。
    """
    Cn = set(aztec_cells(n))
    Cn1 = set(aztec_cells(n + 1))

    # 步骤 2：分类 + 滑
    stayed = []      # 不动的骨牌
    slid = []        # 滑出去的骨牌
    for d in tiling_n:
        od = outward_dirs(d, Cn)
        if od:
            # 朝外：沿第一个朝外方向平移一格
            dd = od[0]
            a, b = tuple(d)
            na = (a[0] + dd[0], a[1] + dd[1])
            nb = (b[0] + dd[0], b[1] + dd[1])
            slid.append(frozenset((na, nb)))
        else:
            stayed.append(d)

    placed = frozenset(stayed) | frozenset(slid)
    covered = set()
    for d in placed:
        covered |= set(d)

    # 检查：所有骨牌都在 Cn1 内
    if not all(d <= Cn1 for d in placed):
        return [], "滑出界"

    remaining = Cn1 - covered

    # 步骤 3：剩余空格必须恰好切成 2x2 方块
    sols = exact_cover_2x2(remaining)
    if not sols:
        return [], "剩余空格无法切成 2x2 方块"

    # 步骤 4：每个 2x2 方块 2 种补法
    results = []
    for blocks in sols:
        for choice in itertools.product([0, 1], repeat=len(blocks)):
            extra = []
            for blk, c in zip(blocks, choice):
                xs = sorted({p[0] for p in blk})
                ys = sorted({p[1] for p in blk})
                if c == 0:  # 横
                    extra.append(frozenset(((xs[0], ys[0]), (xs[1], ys[0]))))
                    extra.append(frozenset(((xs[0], ys[1]), (xs[1], ys[1]))))
                else:       # 竖
                    extra.append(frozenset(((xs[0], ys[0]), (xs[0], ys[1]))))
                    extra.append(frozenset(((xs[1], ys[0]), (xs[1], ys[1]))))
            full = frozenset(placed) | frozenset(extra)
            cov = set()
            for d in full:
                cov |= set(d)
            if cov == Cn1 and all(d <= Cn1 for d in full):
                results.append(full)
    return results, "ok"


def main():
    print("=" * 74)
    print("EKLP shuffle: n=1 -> n=2 (rigorous)")
    print("=" * 74)

    C1 = set(aztec_cells(1))
    C2 = set(aztec_cells(2))
    T1 = all_tilings(C1)
    T2 = all_tilings(C2)
    print("A(1) =", len(T1), "  A(2) =", len(T2))
    print()

    all_produced = set()
    for ti, t in enumerate(T1):
        print("-" * 74)
        show_tiling(t, C1, "n=1 tiling #%d:" % (ti + 1))
        res, msg = shuffle_once(t, 1)
        print("  shuffle result: %s, produced %d n=2 tilings" % (msg, len(res)))
        for r in res:
            all_produced.add(r)
        print()

    print("=" * 74)
    print("Global check")
    print("=" * 74)
    print("  distinct n=2 tilings produced =", len(all_produced))
    print("  A(2) =", len(T2))
    print("  produced == all n=2 tilings?", all_produced == set(T2))
    print()

    # ---------------- n=2 -> n=3 ----------------
    print("=" * 74)
    print("EKLP shuffle: n=2 -> n=3")
    print("=" * 74)
    C3 = set(aztec_cells(3))
    T3 = all_tilings(C3)
    print("A(3) =", len(T3))
    print()

    all_produced3 = set()
    counts = []
    for ti, t in enumerate(T2):
        res, msg = shuffle_once(t, 2)
        counts.append(len(res))
        for r in res:
            all_produced3.add(r)
        print("  n=2 tiling #%d -> %d n=3 tilings (%s)" % (ti + 1, len(res), msg))
    print()
    print("  distinct n=3 tilings produced =", len(all_produced3))
    print("  A(3) =", len(T3))
    print("  produced == all n=3 tilings?", all_produced3 == set(T3))
    print("  per-tiling counts:", counts)
    print("  all counts == 2^3 = 8?", all(c == 8 for c in counts))
    print("  sum of counts =", sum(counts), " (should be 8*8=64 if each gives 8)")
    print()

    # ---------------- 检查剩余空格是否恰好 (n+1) 个 2x2 方块 ----------------
    print("=" * 74)
    print("Check: after slide, remaining cells = exactly (n+1) 2x2 blocks?")
    print("=" * 74)
    for n in (1, 2):
        Cn = set(aztec_cells(n))
        Cn1 = set(aztec_cells(n + 1))
        Tn = all_tilings(Cn)
        ok_all = True
        for t in Tn:
            stayed, slid = [], []
            for d in t:
                od = outward_dirs(d, Cn)
                if od:
                    dd = od[0]
                    a, b = tuple(d)
                    slid.append(frozenset(((a[0] + dd[0], a[1] + dd[1]),
                                           (b[0] + dd[0], b[1] + dd[1]))))
                else:
                    stayed.append(d)
            placed = frozenset(stayed) | frozenset(slid)
            covered = set()
            for d in placed:
                covered |= set(d)
            remaining = Cn1 - covered
            sols = exact_cover_2x2(remaining)
            nblocks = len(sols[0]) if sols else -1
            if nblocks != n + 1:
                ok_all = False
                print("  n=%d: remaining=%d cells, 2x2 blocks=%d (expected %d) MISMATCH"
                      % (n, len(remaining), nblocks, n + 1))
        if ok_all:
            print("  n=%d: all tilings -> remaining cells = exactly %d 2x2 blocks  OK"
                  % (n, n + 1))
    print()


if __name__ == "__main__":
    main()
