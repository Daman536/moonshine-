# -*- coding: utf-8 -*-
"""
probe_eklp6.py -- 干净地枚举洗牌的合法平移方案，反推真实规则。

规则框架（由 n=1 数据确证）：
  - 每张多米诺平移一格（8 个方向之一）；
  - 平移后全部落在 AD(n+1) 内、互不重叠；
  - 剩余空格（洞）的铺法数恰好 = 2^(n+1)。

本脚本：
  A. 对 n=1（2 种铺法）、n=2（8 种铺法）枚举全部合法方案，
     显式打印每张骨牌的 位移向量 和 箭头方向（黑->白）。
  B. 对每个候选规则（箭头的各种变换），检查它是否对每种铺法
     都选中一个合法方案，且诱导的全局映射是单射。

候选规则（f(箭头) -> 位移）：
  R1: 位移 = 箭头          (黑->白方向)
  R2: 位移 = -箭头
  R3: 位移 = CW(箭头)      (顺时针旋转90度)
  R4: 位移 = CCW(箭头)
  R5: 位移 = swap(箭头)    (沿主对角线 y=x 反射)
  R6: 位移 = antiswap(箭头) (沿反对角线 y=-x 反射)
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


def count_tilings(cells):
    cells = frozenset(cells)
    if not cells:
        return 1
    c = min(cells)
    total = 0
    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nb = (c[0] + di, c[1] + dj)
        if nb in cells:
            total += count_tilings(cells - {c, nb})
    return total


def arrow_bw(domino):
    """箭头方向 = 黑格(i+j 偶) -> 白格。"""
    a, b = tuple(domino)
    if (a[0] + a[1]) % 2 == 0:
        black, white = a, b
    else:
        black, white = b, a
    return (white[0] - black[0], white[1] - black[1]), black, white


def valid_assignments(tiling, n):
    """枚举所有合法平移方案。返回 [(位移字典 {orig: disp}, 洞铺法数), ...]"""
    Cn1 = frozenset(aztec_cells(n + 1))
    dominoes = sorted(tiling, key=lambda d: sorted(d))
    want = 2 ** (n + 1)
    results = []

    def rec(idx, disp, placed_cells):
        if idx == len(dominoes):
            holes = set(Cn1) - placed_cells
            cnt = count_tilings(holes)
            if cnt == want:
                results.append((dict(disp), cnt))
            return
        d = dominoes[idx]
        a, b = tuple(d)
        for (di, dj) in DIRS8:
            na, nb = (a[0] + di, a[1] + dj), (b[0] + di, b[1] + dj)
            nd = (na, nb)
            if na in Cn1 and nb in Cn1 and na not in placed_cells and nb not in placed_cells:
                nd = dict(disp)
                nd[d] = (di, dj)
                rec(idx + 1, nd, placed_cells | {na, nb})

    rec(0, {}, frozenset())
    return results


def dname(d):
    return {(1, 0): "E", (-1, 0): "W", (0, 1): "N", (0, -1): "S",
            (1, 1): "NE", (1, -1): "SE", (-1, 1): "NW", (-1, -1): "SW"}.get(d, str(d))


RULES = {
    "R1 位移=箭头": lambda ad: ad,
    "R2 位移=-箭头": lambda ad: (-ad[0], -ad[1]),
    "R3 CW(箭头)": lambda ad: (ad[1], -ad[0]),
    "R4 CCW(箭头)": lambda ad: (-ad[1], ad[0]),
    "R5 swap(箭头)": lambda ad: (ad[1], ad[0]),
    "R6 antiswap(箭头)": lambda ad: (-ad[1], -ad[0]),
}


def main():
    for n in (1, 2):
        Cn = frozenset(aztec_cells(n))
        Tn = all_tilings(Cn)
        print("=" * 74)
        print("n=%d: %d 种铺法" % (n, len(Tn)))
        print("=" * 74)
        for ti, T in enumerate(Tn):
            assigns = valid_assignments(T, n)
            print("铺法 #%d: 合法方案数 = %d" % (ti + 1, len(assigns)))
            for k, (disp, cnt) in enumerate(assigns):
                if len(assigns) <= 8:
                    print("  方案 %d (洞铺法数=%d):" % (k + 1, cnt))
                    for d in sorted(disp, key=lambda x: sorted(x)):
                        ad, blk, wht = arrow_bw(d)
                        print("    %s 黑=%s 白=%s 箭头=%s -> 位移 %s"
                              % (sorted(d), blk, wht, dname(ad), dname(disp[d])))
            print()
        print()

    # ---------- 测试候选规则 ----------
    print("=" * 74)
    print("候选规则测试：规则是否对每种铺法给出合法方案，且全局单射")
    print("=" * 74)
    for rname, rf in RULES.items():
        ok_all = True
        images = {}
        for n in (1, 2):
            Cn1 = frozenset(aztec_cells(n + 1))
            Tn = all_tilings(aztec_cells(n))
            for T in Tn:
                slid = []
                fail = None
                for d in T:
                    ad, blk, wht = arrow_bw(d)
                    mv = rf(ad)
                    na, nb = (blk[0] + mv[0], blk[1] + mv[1]), (wht[0] + mv[0], wht[1] + mv[1])
                    if na not in Cn1 or nb not in Cn1:
                        fail = "出界"
                        break
                    slid.append(frozenset((na, nb)))
                if fail:
                    ok_all = False
                    break
                cells = set()
                for s in slid:
                    if s & cells:
                        fail = "碰撞"
                        break
                    cells |= set(s)
                if fail:
                    ok_all = False
                    break
                holes = set(Cn1) - cells
                if count_tilings(holes) != 2 ** (n + 1):
                    ok_all = False
                    fail = "洞铺法数=%d" % count_tilings(holes)
                    break
                # 记录像（洞的每种铺法 = 一种完整铺法）
                hole_tilings = []
                def enum_holes(rem, acc):
                    if not rem:
                        hole_tilings.append(frozenset(acc))
                        return
                    c = min(rem)
                    for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nb2 = (c[0] + di, c[1] + dj)
                        if nb2 in rem:
                            enum_holes(rem - {c, nb2}, acc + [frozenset((c, nb2))])
                enum_holes(holes, [])
                for ht in hole_tilings:
                    full = frozenset(slid) | ht
                    images[full] = images.get(full, 0) + 1
        if ok_all:
            mult = {}
            for v in images.values():
                mult[v] = mult.get(v, 0) + 1
            total = sum(1 for _ in images)
            print("  %s: 每层合法, 像数=%d, 重数分布=%s" % (rname, total, mult))
        else:
            print("  %s: 失败 (%s)" % (rname, fail))


if __name__ == "__main__":
    main()
