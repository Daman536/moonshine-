# -*- coding: utf-8 -*-
"""
probe_eklp4.py -- 从数据反推 EKLP 洗牌的真实规则。

背景：n=1->2 时"每张骨牌向外滑一格"成立（已验证）。
      n=2->3 时该规则失败。所以真实规则与"向外滑"不同。

方法：不猜规则，直接穷举。
  对 AD(2) 的每种铺法（8 种），枚举每张骨牌的所有可能的
  "平移一格"（8 个方向：4 正交 + 4 对角），要求：
    (a) 平移后的所有骨牌都落在 AD(3) 内；
    (b) 互不重叠；
    (c) AD(3) 中剩余空格恰好能切成 3 个互不重叠的 2x2 方块。
  每个合法的平移方案 + 每个方块横/竖补法 = 一种 AD(3) 铺法。

验证目标：
  (1) 每种 AD(2) 铺法是否恰好有合法平移方案？
      方案数是 1（规则唯一确定）还是多个（需要消歧）？
  (2) 每种铺法是否恰好产生 2^3 = 8 种 AD(3) 铺法？
  (3) 全体 8x8 = 64 种是否恰好覆盖 AD(3) 的全部 64 种铺法、各一次？
  (4) 打印每张骨牌"从哪滑到哪"，用于反推局部规则
      （对照箭头方向：黑格->白格）。
"""

import sys
import os
import itertools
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
    """把 cells 恰好切成互不重叠的 2x2 方块；返回所有切法。"""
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


def arrow_dir(domino):
    """箭头方向：黑格(i+j 偶) -> 白格。返回 (方向, 黑格, 白格)。"""
    a, b = tuple(domino)
    a_black = (a[0] + a[1]) % 2 == 0
    black, white = (a, b) if a_black else (b, a)
    return (white[0] - black[0], white[1] - black[1]), black, white


def slide_assignments(tiling, Cn1, want_blocks):
    """枚举所有合法平移方案。

    每张骨牌独立选 8 个方向之一平移一格；
    要求平移后全部落在 Cn1 内、互不重叠，
    且剩余空格恰好切成 want_blocks 个互不重叠的 2x2 方块。
    返回 [(slid_list, blocks_tuple), ...]
    """
    dominoes = sorted(tiling, key=lambda d: sorted(d))
    n_dom = len(dominoes)
    results = []

    def rec(idx, placed, used_cells):
        if idx == n_dom:
            covered = set(used_cells)
            remaining = set(Cn1) - covered
            sols = exact_cover_2x2(remaining)
            for blocks in sols:
                if len(blocks) == want_blocks:
                    results.append((list(placed), blocks))
            return
        d = dominoes[idx]
        a, b = tuple(d)
        for (di, dj) in DIRS8:
            nd = frozenset(((a[0] + di, a[1] + dj), (b[0] + di, b[1] + dj)))
            if nd <= Cn1 and not (nd & used_cells):
                rec(idx + 1, placed + [nd], used_cells | nd)

    rec(0, [], frozenset())
    return results


def fill_tilings(blocks):
    """每个 2x2 方块横/竖 2 种补法，返回所有组合的骨牌列表。"""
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


def dname(d):
    return {(1, 0): "R", (-1, 0): "L", (0, 1): "U", (0, -1): "D",
            (1, 1): "NE", (1, -1): "SE", (-1, 1): "NW", (-1, -1): "SW"}.get(d, str(d))


def main():
    C1 = frozenset(aztec_cells(1))
    C2 = frozenset(aztec_cells(2))
    C3 = frozenset(aztec_cells(3))
    T2 = all_tilings(C2)
    T3 = all_tilings(C3)
    print("A(2) =", len(T2), "  A(3) =", len(T3))
    print()

    produced = {}          # n=3 铺法 -> 由哪些 (T, assignment) 产生
    assign_counts = []
    rule_log = []          # (原骨牌, 箭头方向, 滑动方向)

    for ti, T in enumerate(T2):
        assigns = slide_assignments(T, C3, 3)
        assign_counts.append(len(assigns))
        print("n=2 铺法 #%d: 合法平移方案数 = %d" % (ti + 1, len(assigns)))
        if not assigns:
            print("   !! 无合法平移方案 —— '全体平移一格'假设死亡")
            continue
        n_fill = 0
        for k, (slid, blocks) in enumerate(assigns):
            fills = fill_tilings(blocks)
            n_fill += len(fills)
            full_tilings_k = [frozenset(slid) | f for f in fills]
            for ft in full_tilings_k:
                produced[ft] = produced.get(ft, 0) + 1
            if ti == 0 or len(assigns) <= 3:
                print("   方案 %d:" % (k + 1))
                for orig, new in zip(sorted(T, key=lambda d: sorted(d)), slid):
                    ad, blk, wht = arrow_dir(orig)
                    move = (tuple(sorted(new))[0][0] - tuple(sorted(orig))[0][0],
                            tuple(sorted(new))[0][0] * 0)  # placeholder
                    # 计算实际位移：取 new 里任一格与 orig 对应格的差
                    o = sorted(orig)[0]
                    # new 中与 o 最接近的格
                    cand = min(sorted(new), key=lambda p: abs(p[0] - o[0]) + abs(p[1] - o[1]))
                    mv = (cand[0] - o[0], cand[1] - o[1])
                    print("      %s 箭头=%s -> 滑 %s" %
                          (sorted(orig), dname(ad), dname(mv)))
                    rule_log.append((sorted(orig), dname(ad), dname(mv)))
        print("   产生的 n=3 铺法数 = %d (期望 8)" % n_fill)
        print()

    print("=" * 74)
    print("全局检验")
    print("=" * 74)
    print("  产生的不同 n=3 铺法数 =", len(produced), " (A(3) =", len(T3), ")")
    print("  覆盖全部?", set(produced) == set(T3))
    mult = {}
    for v in produced.values():
        mult[v] = mult.get(v, 0) + 1
    print("  产生重数分布:", mult)
    print("  每种 n=2 铺法的合法平移方案数:", assign_counts)
    print()

    print("=" * 74)
    print("规则反推：骨牌 (箭头方向) -> 滑动方向 的所有观测")
    print("=" * 74)
    seen = {}
    for (cells, ad, mv) in rule_log:
        key = (tuple(sorted(cells)), ad)
        seen.setdefault(key, set()).add(mv)
    for key in sorted(seen):
        cells, ad = key
        print("  %s 箭头=%s -> 滑 %s" % (list(cells), ad, sorted(seen[key])))


if __name__ == "__main__":
    main()
