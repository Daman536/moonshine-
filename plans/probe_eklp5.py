# -*- coding: utf-8 -*-
"""
probe_eklp5.py -- 验证从数据反推出的确定性洗牌规则。

probe_eklp4.py 的发现：在 6 种"平移方案唯一"的 n=2 铺法里，
每张骨牌的滑动方向都严格等于"箭头方向交换分量"：
    箭头 E(1,0)  -> 滑 N(0,1)
    箭头 N(0,1)  -> 滑 E(1,0)
    箭头 W(-1,0) -> 滑 S(0,-1)
    箭头 S(0,-1) -> 滑 W(-1,0)
（箭头 = 从黑格 (i+j 偶) 指向白格。）

本脚本把这个规则作为确定性规则，验证：
  n=1->2, n=2->3, n=3->4:
    (a) 规则产生的平移无碰撞、不出界；
    (b) 剩余空格恰好切成 (n+1) 个互不重叠的 2x2 方块；
    (c) 每种铺法产生恰好 2^(n+1) 种铺法；
    (d) 全体像恰好覆盖 A(n+1) 种铺法、每个恰好一次（单射+满射）。
"""

import sys
import os
import itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_aztec_figs import aztec_cells

DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))
SWAP = {(1, 0): (0, 1), (0, 1): (1, 0), (-1, 0): (0, -1), (0, -1): (-1, 0)}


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


def arrow_of(domino):
    """箭头方向 = 黑格(i+j 偶) -> 白格。"""
    a, b = tuple(domino)
    if (a[0] + a[1]) % 2 == 0:
        black, white = a, b
    else:
        black, white = b, a
    return (white[0] - black[0], white[1] - black[1])


def shuffle_rule(tiling, n):
    """确定性洗牌：滑 = 箭头交换分量。返回 (slid 列表, 剩余空格)。"""
    Cn1 = frozenset(aztec_cells(n + 1))
    slid = []
    for d in tiling:
        a, b = tuple(d)
        ad = arrow_of(d)
        mv = SWAP[ad]
        na = (a[0] + mv[0], a[1] + mv[1])
        nb = (b[0] + mv[0], b[1] + mv[1])
        nd = frozenset((na, nb))
        if not nd <= Cn1:
            return None, None, "滑出界: %s" % (sorted(nd),)
        slid.append(nd)
    covered = set()
    for s in slid:
        covered |= set(s)
    if len(covered) != 2 * len(slid):
        return None, None, "滑碰撞"
    remaining = set(Cn1) - covered
    return slid, remaining, "ok"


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


def verify_level(n):
    """验证 n -> n+1 一层。返回 bool。"""
    Cn = frozenset(aztec_cells(n))
    Cn1 = frozenset(aztec_cells(n + 1))
    Tn = all_tilings(Cn)
    Tn1 = all_tilings(Cn1)
    produced = {}
    for t in Tn:
        slid, remaining, msg = shuffle_rule(t, n)
        if msg != "ok":
            print("  n=%d: 规则失败 (%s)" % (n, msg))
            return False
        sols = exact_cover_2x2(remaining)
        if len(sols) != 1:
            print("  n=%d: 剩余 %d 格有 %d 种切法 (期望恰好 1)" % (n, len(remaining), len(sols)))
            return False
        blocks = sols[0]
        if len(blocks) != n + 1:
            print("  n=%d: 剩余空格切成 %d 个 2x2 方块 (期望 n+1=%d)"
                  % (n, len(blocks), n + 1))
            return False
        fills = fill_tilings(blocks)
        if len(fills) != 2 ** (n + 1):
            print("  n=%d: 补法数 %d != 2^%d" % (n, len(fills), n + 1))
            return False
        for f in fills:
            full = frozenset(slid) | f
            cov = set()
            for d in full:
                cov |= set(d)
            if cov != set(Cn1):
                print("  n=%d: 拼出的铺法没有覆盖整个 AD(%d)" % (n, n + 1))
                return False
            produced[full] = produced.get(full, 0) + 1
    cover = set(produced) == set(Tn1)
    mult_ok = all(v == 1 for v in produced.values())
    print("  n=%d -> %d: A=%d, 像=%d, 覆盖全部? %s, 每像恰好一次? %s"
          % (n, n + 1, len(Tn), len(produced), cover, mult_ok))
    return cover and mult_ok


def main():
    print("=" * 74)
    print("确定性规则: 滑动方向 = 箭头(黑->白)交换分量 (E<->N, W<->S)")
    print("=" * 74)
    ok = True
    for n in (1, 2, 3):
        if not verify_level(n):
            ok = False
            break
    print()
    if ok:
        print("=> 规则在 n=1->2, 2->3, 3->4 全部验证通过:")
        print("   ① 删 = 无需显式删除：滑出界/无家可归的骨牌自然消失？——不对，")
        print("      本规则里每张骨牌都滑。真正等价的表述见下。")
        print("   每种 n 阶铺法 -> 恰好 2^(n+1) 种 (n+1) 阶铺法，且是双射层面覆盖。")
        print("   因此 A(n+1) = 2^(n+1) * A(n)，A(n) = 2^(n(n+1)/2)。")
    else:
        print("=> 规则失败，需要继续反推。")


if __name__ == "__main__":
    main()
