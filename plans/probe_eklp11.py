# -*- coding: utf-8 -*-
"""
probe_eklp11.py -- 经典 EKLP 规则的直接检验。

规则（无序颜色对 -> 位移，4 色染色 c(i,j)=(i mod 2, j mod 2)）：
  {(0,0),(0,1)} 竖排偶x -> E (1,0)
  {(0,0),(1,0)} 横排偶y -> N (0,1)
  {(1,0),(1,1)} 竖排奇x -> W (-1,0)
  {(0,1),(1,1)} 横排奇y -> S (0,-1)

流程：每张骨牌按规则平移一格；平移出 AD(n+1) 的【删除】；
剩余骨牌不得重叠；洞必须恰切成 (n+1) 个 2x2 方块；每块 2 种补法。

检验 n=1->2, 2->3, 3->4：覆盖 + 全局单射 + 每铺法恰 2^(n+1) 像。
"""

import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_aztec_figs import aztec_cells

DIRS4 = ((1, 0), (-1, 0), (0, 1), (0, -1))

RULE = {
    frozenset([(0, 0), (0, 1)]): (1, 0),    # E
    frozenset([(0, 0), (1, 0)]): (0, 1),    # N
    frozenset([(1, 0), (1, 1)]): (-1, 0),   # W
    frozenset([(0, 1), (1, 1)]): (0, -1),   # S
}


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


def shuffle(tiling, n):
    """返回 (kept, blocks) 或 (None, 原因)。"""
    Cn1 = frozenset(aztec_cells(n + 1))
    kept = []
    covered = set()
    deleted = 0
    for d in tiling:
        pair = frozenset((c % 2 for c in ()) )  # placeholder
        a, b = tuple(d)
        pair = frozenset([(a[0] % 2, a[1] % 2), (b[0] % 2, b[1] % 2)])
        mv = RULE[pair]
        nd = frozenset(((a[0] + mv[0], a[1] + mv[1]),
                        (b[0] + mv[0], b[1] + mv[1])))
        if not nd <= Cn1:
            deleted += 1
            continue
        if nd & covered:
            return None, "重叠 %s" % (sorted(nd),)
        kept.append(nd)
        covered |= set(nd)
    holes = set(Cn1) - covered
    sols = exact_cover_2x2(holes)
    good = [s for s in sols if len(s) == n + 1]
    if len(good) == 0:
        return None, "洞无法切 %d 块 (剩余%d格)" % (n + 1, len(holes))
    if len(good) > 1:
        return None, "洞有 %d 种切法" % len(good)
    return (kept, good[0], deleted), None


def main():
    for n in (1, 2, 3):
        Cn = frozenset(aztec_cells(n))
        Cn1 = frozenset(aztec_cells(n + 1))
        Tn = all_tilings(Cn)
        Tn1 = all_tilings(Cn1)
        produced = {}
        fail = None
        dels = set()
        for T in Tn:
            res, err = shuffle(T, n)
            if res is None:
                fail = "铺法 %s: %s" % (sorted(map(sorted, T))[:2], err)
                break
            kept, blocks, deleted = res
            dels.add(deleted)
            for ft in fill_tilings(blocks):
                produced[frozenset(kept) | ft] = \
                    produced.get(frozenset(kept) | ft, 0) + 1
        print("n=%d->%d:" % (n, n + 1))
        if fail:
            print("  失败 -- %s" % fail)
            continue
        cover = set(produced) == set(Tn1)
        mult = {}
        for v in produced.values():
            mult[v] = mult.get(v, 0) + 1
        inj = mult == {1: len(Tn1)}
        print("  像数=%d/%d 覆盖=%s 单射=%s 删除数集合=%s"
              % (len(produced), len(Tn1), cover, inj, sorted(dels)))


if __name__ == "__main__":
    main()
