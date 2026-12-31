# -*- coding: utf-8 -*-
"""
probe_eklp13.py -- EKLP 洗牌的最终框架判定。

计数论证（关键！）：
  AD(n) 有 2n(n+1) 格 = n(n+1) 张骨牌；AD(n+1) 有 2(n+1)(n+2) 格。
  新铺法 = 旧骨牌幸存者 + 2×2 补块（(n+1) 块 × 每块 2 张 = 2(n+1) 张）。
  总数 (n+1)(n+2) = 幸存者 + 2(n+1)  =>  幸存者 = n(n+1) = 全部！
  所以【没有删除】：每张旧骨牌都必须出现在新铺法中（移动或原地不动），
  且互不重叠；洞恰好 4(n+1) 格 = (n+1) 个 2×2 方块（唯一切法）。

本脚本：
  A. n=1,2 每种铺法，穷举每张骨牌 9 种动作（不动 或 8 个单位向量平移），
     要求全在 AD(n+1) 内、不重叠、洞恰有唯一 (n+1) 块 2×2 切法。
     打印每铺法的方案数与全部方案明细。
  B. 从方案数=1 的铺法提取 (颜色对, 位置) -> 位移 的样本，
     检验 位移 是否只是 颜色对 的函数。
"""

import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_aztec_figs import aztec_cells

ORTHO = ((1, 0), (-1, 0), (0, 1), (0, -1))
MOVES = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1),
         (1, 1), (1, -1), (-1, 1), (-1, -1))
DNAMES = {(0, 0): "stay", (1, 0): "E", (-1, 0): "W", (0, 1): "N",
          (0, -1): "S", (1, 1): "NE", (1, -1): "SE",
          (-1, 1): "NW", (-1, -1): "SW"}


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


def color(cell):
    return (cell[0] % 2, cell[1] % 2)


def cpair(domino):
    a, b = tuple(domino)
    return frozenset([color(a), color(b)])


def enumerate_assignments(tiling, n):
    """返回 [位移字典列表]，只保留洞恰有唯一 (n+1) 块切法的方案。"""
    Cn1 = frozenset(aztec_cells(n + 1))
    dominoes = sorted(tiling, key=lambda d: sorted(d))
    results = []

    def rec(idx, placed, acc):
        if idx == len(dominoes):
            remaining = set(Cn1) - placed
            sols = exact_cover_2x2(remaining)
            good = [s for s in sols if len(s) == n + 1]
            if len(good) == 1:
                results.append(dict(acc))
            return
        d = dominoes[idx]
        a, b = tuple(d)
        for (di, dj) in MOVES:
            na, nb = (a[0] + di, a[1] + dj), (b[0] + di, b[1] + dj)
            nd = frozenset((na, nb))
            if nd <= Cn1 and not (nd & placed):
                acc.append((d, (di, dj)))
                rec(idx + 1, placed | nd, acc)
                acc.pop()
    rec(0, frozenset(), [])
    return results


def main():
    for n in (1, 2):
        Tn = sorted(all_tilings(aztec_cells(n)),
                    key=lambda t: sorted(map(sorted, t)))
        print("=" * 74)
        print("n=%d: %d 种铺法" % (n, len(Tn)))
        print("=" * 74)
        samples = []
        for ti, T in enumerate(Tn):
            assigns = enumerate_assignments(T, n)
            print("铺法 #%d: 合法方案数 = %d" % (ti + 1, len(assigns)))
            for k, disp in enumerate(assigns):
                if len(assigns) <= 8:
                    print("  方案 %d:" % (k + 1))
                    for d in sorted(disp, key=lambda x: sorted(x)):
                        a, b = tuple(d)
                        print("    %s 色对=%s -> %s"
                              % (sorted(d), sorted(cpair(d)), DNAMES[disp[d]]))
                        samples.append((sorted(d), tuple(sorted(cpair(d))),
                                        disp[d]))
            print()
        # 一致性检验：位移是否只是色对的函数
        table = {}
        conflicts = 0
        for pos, pair, mv in samples:
            if pair in table and table[pair] != mv:
                conflicts += 1
                print("冲突: 色对 %s: %s vs %s (位于 %s)"
                      % (pair, table[pair], mv, pos))
            table.setdefault(pair, mv)
        print("样本数=%d, 色对冲突=%d" % (len(samples), conflicts))
        print("色对表:")
        for p in sorted(table):
            print("  %s -> %s" % (p, DNAMES[table[p]]))
        print()


if __name__ == "__main__":
    main()
