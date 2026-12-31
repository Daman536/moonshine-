# -*- coding: utf-8 -*-
"""
probe_eklp10.py -- 修正判据后重新提取规则。

关键修正：洞的判据不是 count_tilings==2^(n+1)，
而是【洞恰有唯一一种切成 (n+1) 个互不重叠 2x2 方块的方法】。
（n=1 外滑方案的洞是 2x4 矩形：5 种铺法但唯一 2x2 切法 -> 4 种补法。）

步骤：
  A. n=1,2 每种铺法，4 方向穷举位移方案（界内、不重叠、
     洞恰有唯一 (n+1) 块切法），统计每铺法方案数。
  B. 只用方案数=1 的铺法提取 颜色对->位移 表，检验 n=1 与 n=2 一致性。
  C. 若一致，作为确定规则在 n=1,2,3 全检验（覆盖+单射）。
"""

import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_aztec_figs import aztec_cells

DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))


def all_tilings(cells):
    cells = frozenset(cells)
    out = []
    def rec(rem, acc):
        if not rem:
            out.append(frozenset(acc))
            return
        c = min(rem)
        for di, dj in DIRS4:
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
    return (color(a), color(b)) if a <= b else (color(b), color(a))


def enumerate_assignments(tiling, n):
    """返回 {位移方案: 切法数}，只保留切法数==1 的（唯一切法）。"""
    Cn1 = frozenset(aztec_cells(n + 1))
    dominoes = sorted(tiling, key=lambda d: sorted(d))
    disp_map = {}

    def rec(idx, placed, acc):
        if idx == len(dominoes):
            remaining = set(Cn1) - placed
            sols = exact_cover_2x2(remaining)
            good = [b for b in sols if len(b) == n + 1]
            if len(good) == 1:
                key = tuple(sorted(acc))
                disp_map[key] = disp_map.get(key, 0) + 1
            return
        d = dominoes[idx]
        a, b = tuple(d)
        for (di, dj) in DIRS4:
            na, nb = (a[0] + di, a[1] + dj), (b[0] + di, b[1] + dj)
            nd = frozenset((na, nb))
            if nd <= Cn1 and not (nd & placed):
                rec(idx + 1, placed | nd, acc + [(d, (di, dj))])
    rec(0, frozenset(), [])
    return disp_map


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


def main():
    # ---------- A+B. 提取 ----------
    table = {}
    conflicts = 0
    for n in (1, 2):
        Tn = sorted(all_tilings(aztec_cells(n)),
                    key=lambda t: sorted(map(sorted, t)))
        counts = []
        for T in Tn:
            dm = enumerate_assignments(T, n)
            counts.append(len(dm))
            if len(dm) != 1:
                continue
            disp = dict(list(dm.keys())[0])
            for d, mv in disp.items():
                k = cpair(d)
                if k in table and table[k] != mv:
                    conflicts += 1
                    print("冲突: %s -> %s vs %s (n=%d)"
                          % (k, table[k], mv, n))
                table[k] = mv
        print("n=%d 各铺法唯一方案数: %s" % (n, counts))
    print("冲突=%d" % conflicts)
    print("规则表：")
    for k in sorted(table):
        print("  %s -> %s" % (k, table[k]))
    if conflicts or len(table) != 8:
        print("!! 表不完整或有冲突，停止")
        return

    # ---------- C. 确定性检验 ----------
    print()
    print("=" * 74)
    RULE = lambda d: table[cpair(d)]
    for n in (1, 2, 3):
        Cn = frozenset(aztec_cells(n))
        Cn1 = frozenset(aztec_cells(n + 1))
        Tn = all_tilings(Cn)
        Tn1 = all_tilings(Cn1)
        produced = {}
        fail = None
        for T in Tn:
            kept = []
            covered = set()
            for d in T:
                mv = RULE(d)
                a, b = tuple(d)
                nd = frozenset(((a[0] + mv[0], a[1] + mv[1]),
                                (b[0] + mv[0], b[1] + mv[1])))
                if not nd <= Cn1:
                    fail = "出界 dom=%s" % sorted(d)
                    break
                if nd & covered:
                    fail = "重叠 dom=%s" % sorted(d)
                    break
                kept.append(nd)
                covered |= set(nd)
            if fail:
                break
            holes = set(Cn1) - covered
            sols = exact_cover_2x2(holes)
            good = [b for b in sols if len(b) == n + 1]
            if len(good) != 1:
                fail = "洞切法数=%d (期望1)" % len(good)
                break
            for ft in fill_tilings(good[0]):
                full = frozenset(kept) | ft
                produced[full] = produced.get(full, 0) + 1
        if fail:
            print("  n=%d->%d: 失败 -- %s" % (n, n + 1, fail))
            continue
        if set(produced) != set(Tn1):
            print("  n=%d->%d: 覆盖不全 %d/%d"
                  % (n, n + 1, len(produced), len(Tn1)))
            continue
        mult = {}
        for v in produced.values():
            mult[v] = mult.get(v, 0) + 1
        if mult == {1: len(Tn1)}:
            print("  n=%d->%d: 通过! 像=%d, 全局单射"
                  % (n, n + 1, len(produced)))
        else:
            print("  n=%d->%d: 重数非1: %s"
                  % (n, n + 1, sorted(mult.items())[:5]))


if __name__ == "__main__":
    main()
