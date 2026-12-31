# -*- coding: utf-8 -*-
"""
probe_eklp3.py -- 实现真正的 EKLP 多米诺洗牌规则，并穷举验证。

真正的 EKLP 规则（用棋盘染色表述）：
  把 AD(n) 染成黑白棋盘。每张多米诺盖住一黑一白两格，
  定义它的"箭头" = 从黑格指向白格的方向 d（四个方向之一）。

  ① 删：如果白格沿 d 再走一步就离开 AD(n)（即箭头指向外），删掉这张骨牌。
  ② 滑：剩下的每张骨牌沿自己的箭头平移一格：{b, w} -> {w, w+d}。
       (保持白格不动，黑格从 b 换成 w+d；被删骨牌留下的空格正好接住它。)
  ③ 补：滑完后 AD(n+1) 里没被盖住的格子，恰好组成 (n+1) 个互不重叠的
       2x2 方块；每个方块横/竖 2 种补法。

验证目标：
  (a) 滑无碰撞、无出界；
  (b) 剩余空格 = 恰好 (n+1) 个互不重叠 2x2 方块；
  (c) 每种 n 阶铺法 -> 恰好 2^(n+1) 种 (n+1) 阶铺法；
  (d) 所有像两两不同，且并起来 = 全部 A(n+1) 种铺法（即洗牌是双射层面的）。
  (e) 黑->白 和 白->黑 两种约定都试，看哪种成立。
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


def exact_cover_2x2(cells):
    """把 cells 恰好切成互不重叠的 2x2 方块，返回所有切法。"""
    cells = frozenset(cells)
    blocks = []
    for (i, j) in cells:
        blk = frozenset({(i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)})
        if blk <= cells:
            blocks.append(blk)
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


def fill_options(blocks):
    """每个 2x2 方块给出 2 种铺法（横/竖）。"""
    out = []
    for blk in blocks:
        xs = sorted({p[0] for p in blk})
        ys = sorted({p[1] for p in blk})
        h = [frozenset(((xs[0], ys[0]), (xs[1], ys[0]))),
             frozenset(((xs[0], ys[1]), (xs[1], ys[1])))]
        v = [frozenset(((xs[0], ys[0]), (xs[0], ys[1]))),
             frozenset(((xs[1], ys[0]), (xs[1], ys[1])))]
        out.append([h, v])
    return out


def eklp_shuffle(tiling, n, black_first):
    """EKLP 洗牌：n 阶铺法 -> (n+1) 阶铺法列表。

    black_first=True: 箭头 = 黑格 -> 白格
    black_first=False: 箭头 = 白格 -> 黑格
    返回 (结果列表, 诊断信息)。
    """
    Cn = frozenset(aztec_cells(n))
    Cn1 = frozenset(aztec_cells(n + 1))

    deleted, kept = [], []
    for d in tiling:
        a, b = tuple(d)
        # 判断 a、b 的颜色（棋盘: (i+j)%2==0 为黑）
        a_black = (a[0] + a[1]) % 2 == 0
        b_black = (b[0] + b[1]) % 2 == 0
        if black_first:
            src, dst = (a, b) if a_black else (b, a)
        else:
            src, dst = (a, b) if not a_black else (b, a)
        # 箭头方向 = dst - src
        dd = (dst[0] - src[0], dst[1] - src[1])
        # ① 删：dst 沿 dd 再走一步离开 AD(n)？
        nxt = (dst[0] + dd[0], dst[1] + dd[1])
        if nxt not in Cn:
            deleted.append((src, dst, dd))
        else:
            kept.append((src, dst, dd))

    # ② 滑：{src, dst} -> {dst, dst+dd}
    slid = []
    for (src, dst, dd) in kept:
        new = frozenset((dst, (dst[0] + dd[0], dst[1] + dd[1])))
        if not new <= Cn1:
            return [], "滑出界: %s" % (sorted(new),)
        slid.append(new)

    # 检查碰撞
    seen = {}
    for s in slid:
        for c in s:
            if c in seen:
                return [], "滑碰撞 at %s" % (c,)
            seen[c] = True

    covered = set()
    for s in slid:
        covered |= set(s)
    remaining = set(Cn1) - covered

    # ③ 补：剩余空格切成互不重叠 2x2 方块
    sols = exact_cover_2x2(remaining)
    if not sols:
        return [], "剩余 %d 格无法切成 2x2 方块" % len(remaining)

    results = []
    for blocks in sols:
        opts = fill_options(blocks)
        for choice in itertools.product(*opts):
            full = frozenset(slid) | frozenset(itertools.chain(*choice))
            cov = set()
            for d in full:
                cov |= set(d)
            if cov == set(Cn1) and all(d <= Cn1 for d in full):
                results.append(frozenset(full))
    return results, "ok"


def main():
    for black_first in (True, False):
        conv = "黑->白" if black_first else "白->黑"
        print("=" * 74)
        print("约定: 箭头 = %s" % conv)
        print("=" * 74)

        ok_all = True
        prev_tilings = all_tilings(aztec_cells(1))
        all_maps = {}
        for n in (1, 2, 3):
            Cn = frozenset(aztec_cells(n))
            Cn1 = frozenset(aztec_cells(n + 1))
            Tn = all_tilings(Cn)
            Tn1 = all_tilings(Cn1)
            produced = {}
            ok_n = True
            for t in Tn:
                res, msg = eklp_shuffle(t, n, black_first)
                if msg != "ok":
                    print("  n=%d: 洗牌失败 (%s)" % (n, msg))
                    ok_n = False
                    break
                if len(res) != 2 ** (n + 1):
                    print("  n=%d: 某铺法只产生 %d 种 (期望 2^%d=%d)"
                          % (n, len(res), n + 1, 2 ** (n + 1)))
                    ok_n = False
                    break
                for r in res:
                    produced[frozenset(r)] = produced.get(frozenset(r), 0) + 1
            if not ok_n:
                ok_all = False
                break
            # 检查像覆盖全部且重数恰为 1
            cover_all = set(produced) == set(Tn1)
            mult_ok = all(v == 1 for v in produced.values())
            print("  n=%d->%d: A=%d, 像覆盖全部? %s, 每个像重数=1? %s, "
                  "每铺法产生 2^%d 种? 是"
                  % (n, n + 1, len(Tn), cover_all, mult_ok, n + 1))
            if not (cover_all and mult_ok):
                ok_all = False
                break
        if ok_all:
            print("  => 约定 '%s' 下 EKLP 洗牌完全验证通过 (n=1..3)" % conv)
            break
        else:
            print("  => 约定 '%s' 不成立，换一个" % conv)
    print()


if __name__ == "__main__":
    main()
