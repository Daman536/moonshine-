# -*- coding: utf-8 -*-
"""
probe_eklp14.py -- EKLP 洗牌规则的最终验证。

规则（从 probe_eklp13 强制数据反推，并经手工核对全部强制方案）：
  骨牌按字典序取"前格"(i,j)（竖牌=下格，横牌=左格）。
  令 eps = (i + j + n) mod 2。
    竖牌（同 x）：eps=0 -> 东移一格；eps=1 -> 西移一格。
    横牌（同 y）：eps=0 -> 北移一格；eps=1 -> 南移一格。
  （即经典 EKLP 四色箭头规则在本坐标系下的形式——着色原点随 n 平移。）

流程：全部骨牌按规则滑一格（无删除——计数论证：幸存者必须 = n(n+1)），
     要求全部落在 AD(n+1) 内且不重叠；洞恰有唯一 (n+1) 块 2x2 切法；
     每块 2 种补法。

检验 n=1->2, 2->3, 3->4：
  (a) 每种 n 阶铺法成功滑牌、洞唯一切块；
  (b) 每种铺法恰产生 2^(n+1) 种 (n+1) 阶铺法；
  (c) 像集 = 全部 (n+1) 阶铺法，且每个恰好一次（全局双射）。
"""

import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_aztec_figs import aztec_cells

ORTHO = ((1, 0), (-1, 0), (0, 1), (0, -1))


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


def slide_disp(domino, n):
    """规则位移。"""
    a, b = sorted(domino)
    i, j = a
    eps = (i + j + n) % 2
    if a[0] == b[0]:          # 竖牌
        return (1, 0) if eps == 0 else (-1, 0)
    else:                     # 横牌
        return (0, 1) if eps == 0 else (0, -1)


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


def main():
    all_ok = True
    for n in (1, 2, 3, 4):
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
                mv = slide_disp(d, n)
                a, b = tuple(d)
                nd = frozenset(((a[0] + mv[0], a[1] + mv[1]),
                                (b[0] + mv[0], b[1] + mv[1])))
                if not nd <= Cn1:
                    fail = "滑出界: dom=%s mv=%s" % (sorted(d), mv)
                    break
                if nd & covered:
                    fail = "重叠: dom=%s mv=%s" % (sorted(d), mv)
                    break
                kept.append(nd)
                covered |= set(nd)
            if fail:
                break
            holes = set(Cn1) - covered
            sols = exact_cover_2x2(holes)
            good = [s for s in sols if len(s) == n + 1]
            if len(good) != 1:
                fail = "洞切法数=%d (期望唯一, 洞=%d格)" % (len(good), len(holes))
                break
            for ft in fill_tilings(good[0]):
                full = frozenset().union(*kept) | ft
                produced[full] = produced.get(full, 0) + 1
        print("n=%d->%d:" % (n, n + 1))
        if fail:
            print("  失败 -- %s" % fail)
            all_ok = False
            continue
        cover = set(produced) == set(Tn1)
        mult = {}
        for v in produced.values():
            mult[v] = mult.get(v, 0) + 1
        inj = mult == {1: len(Tn1)}
        print("  像=%d/%d 覆盖=%s 全局单射=%s" % (len(produced), len(Tn1), cover, inj))
        if not (cover and inj):
            all_ok = False
    print()
    print("==== 总结 ====")
    print("全部通过" if all_ok else "存在失败")


if __name__ == "__main__":
    main()
