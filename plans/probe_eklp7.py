# -*- coding: utf-8 -*-
"""
probe_eklp7.py -- 正确框架下的 EKLP 洗牌规则判定。

框架（EKLP 论文 Section 6 的真实结构）：
  1. 把 AD(n) 的铺法 T 嵌入 AD(n+1)（同中心）。
  2. 每张骨牌沿 位移=g(箭头) 平移一格（箭头 = 黑格(i+j偶)->白格）。
  3. 平移后超出 AD(n+1) 的骨牌【删除】（真实删除！其原格成为洞）。
  4. 剩余骨牌若重叠则非法（EKLP 中不应发生）。
  5. 洞 = AD(n+1) - 剩余骨牌覆盖；必须恰好切成 (n+1) 个互不重叠的 2x2 方块。
  6. 每个方块 2 种补法 => 2^(n+1) 种 AD(n+1) 铺法。

判定标准（对 n=1->2, 2->3, 3->4）：
  (a) 每种 n 阶铺法都成功（无重叠、洞可切）；
  (b) 每种铺法恰好产生 2^(n+1) 种铺法；
  (c) 产生的像集 == AD(n+1) 全部铺法，且每种的来源唯一（全局单射）。

候选变换 g（8 种）：
  箭头, -箭头, CW(箭头), CCW(箭头), swap(箭头), antiswap(箭头),
  -CW(箭头), -CCW(箭头)
"""

import sys, os, itertools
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


def arrow_bw(domino):
    """箭头 = 黑格(i+j 偶) -> 白格。"""
    a, b = tuple(domino)
    if (a[0] + a[1]) % 2 == 0:
        black, white = a, b
    else:
        black, white = b, a
    return (white[0] - black[0], white[1] - black[1])


def exact_cover_2x2(cells):
    """把 cells 切成互不重叠的 2x2 方块；返回所有切法。"""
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


RULES = {
    "R1 d=+arrow    ": lambda ad: ad,
    "R2 d=-arrow    ": lambda ad: (-ad[0], -ad[1]),
    "R3 d=CW(arrow) ": lambda ad: (ad[1], -ad[0]),
    "R4 d=CCW(arrow)": lambda ad: (-ad[1], ad[0]),
    "R5 d=swap      ": lambda ad: (ad[1], ad[0]),
    "R6 d=antiswap  ": lambda ad: (-ad[1], -ad[0]),
    "R7 d=-CW       ": lambda ad: (-ad[1], ad[0]),
    "R8 d=-CCW      ": lambda ad: (ad[1], -ad[0]),
}


def shuffle(tiling, n, gf):
    """按规则 gf 洗牌一次。返回 (kept_dominoes, hole_blocks) 或 None。"""
    Cn1 = frozenset(aztec_cells(n + 1))
    kept = []
    covered = set()
    for d in tiling:
        ad = arrow_bw(d)
        mv = gf(ad)
        a, b = tuple(d)
        nd = frozenset(((a[0] + mv[0], a[1] + mv[1]),
                        (b[0] + mv[0], b[1] + mv[1])))
        if not nd <= Cn1:
            continue                      # 删除
        if nd & covered:
            return None                   # 重叠 -> 非法
        kept.append(nd)
        covered |= set(nd)
    holes = set(Cn1) - covered
    sols = exact_cover_2x2(holes)
    if len(sols) != 1:
        return None                       # 洞必须恰有唯一 2x2 切法
    blocks = sols[0]
    if len(blocks) != n + 1:
        return None
    return kept, blocks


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
    for rname, gf in RULES.items():
        ok_all = True
        detail = []
        for n in (1, 2, 3):
            Cn = frozenset(aztec_cells(n))
            Cn1 = frozenset(aztec_cells(n + 1))
            Tn = all_tilings(Cn)
            Tn1 = all_tilings(Cn1)
            produced = {}
            fail = None
            for T in Tn:
                res = shuffle(T, n, gf)
                if res is None:
                    fail = "n=%d 某铺法洗牌失败" % n
                    ok_all = False
                    break
                kept, blocks = res
                fills = fill_tilings(blocks)
                if len(fills) != 2 ** (n + 1):
                    fail = "n=%d 补法数=%d" % (n, len(fills))
                    ok_all = False
                    break
                for ft in fills:
                    full = frozenset(kept) | ft
                    produced[full] = produced.get(full, 0) + 1
            if not ok_all:
                detail.append(fail)
                break
            # 全局检验
            if set(produced) != set(Tn1):
                detail.append("n=%d 覆盖不全 (%d/%d)" % (n, len(produced), len(Tn1)))
                ok_all = False
                break
            mult = {}
            for v in produced.values():
                mult[v] = mult.get(v, 0) + 1
            if mult != {1: len(Tn1)}:
                detail.append("n=%d 重数非1: %s" % (n, sorted(mult.items())[:4]))
                ok_all = False
                break
            detail.append("n=%d OK (像=%d, 单射)" % (n, len(produced)))
        if ok_all:
            print("  %s: 全部通过  %s" % (rname, " | ".join(detail)))
        else:
            print("  %s: 失败 -- %s" % (rname, detail[-1]))


if __name__ == "__main__":
    main()
