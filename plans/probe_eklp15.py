# -*- coding: utf-8 -*-
"""
probe_eklp15: 穷举 "有序颜色对 -> 方向" 规则 (4^8 = 65536 种)

框架 (由计数论证确定, 无删除):
  - AD(n) 的每个骨牌平移一格 (4 个正方向之一) 或不动;
  - 全部留在 AD(n+1) 内且不重叠;
  - 洞必须恰有唯一剖分为 (n+1) 个不交 2x2 块;
  - 每块 2 种填法, 产生的像集 == AD(n+1) 全体铺法且全局单射.

有序对: 棋盘二染色, 黑格 = i+j 偶数. 骨牌的有序颜色对 = (黑格颜色, 白格颜色),
颜色 = (i mod 2)*2 + (j mod 2) ∈ {0,1,2,3}. 相邻格黑白异色, 故 realized 有序对恰 8 个.
穷举全部 8 有序对 -> 4 方向 的映射.
"""
import itertools
import sys


def cells(n):
    return [(i, j) for i in range(-n, n + 1) for j in range(-n, n + 1)
            if abs(i) + abs(j) <= n - 1 or True and abs(i) + abs(j) <= n - 1]


def cells2(n):
    # 细胞中心 (i+0.5, j+0.5), |x|+|y| <= n  <=>  |i|+|j| <= 2n-1 (i,j 整数)
    out = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                out.append((i, j))
    return out


def all_tilings(n):
    cs = cells2(n)
    cs_set = set(cs)
    ORTHO = ((1, 0), (0, 1))
    res = []

    def rec(rem, cur):
        if not rem:
            res.append(frozenset(cur))
            return
        a = min(rem)
        for di, dj in ORTHO:
            b = (a[0] + di, a[1] + dj)
            if b in cs_set and b in rem:
                rec(rem - {a, b}, cur | {frozenset((a, b))})

    rec(frozenset(cs), frozenset())
    return res


def exact_cover_2x2(holes):
    hs_set = set(holes)
    blocks = []
    for (i, j) in holes:
        if (i + 1, j) in hs_set and (i, j + 1) in hs_set and (i + 1, j + 1) in hs_set:
            blocks.append(frozenset(((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1))))
    sols = []

    def rec(rem, chosen):
        if not rem:
            sols.append(frozenset(chosen))
            return
        c = min(rem)
        for b in blocks:
            if c in b and b <= rem:
                rec(rem - b, chosen | {b})

    rec(frozenset(holes), frozenset())
    return sols


def fill2(block):
    (i, j) = sorted(block)[0]
    return [frozenset(((i, j), (i + 1, j))), frozenset(((i, j), (i, j + 1)))]


def fill_tilings(blockset):
    opts = [fill2(b) for b in blockset]
    out = []
    for combo in itertools.product(*opts):
        full = frozenset()
        for c in combo:
            full |= c
        out.append(full)
    return out


def opair_index(blk, wht):
    c1 = (blk[0] % 2) * 2 + (blk[1] % 2)
    c2 = (wht[0] % 2) * 2 + (wht[1] % 2)
    return c1 * 4 + c2


DIRS4 = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))


def run(n, table):
    """返回 True / False / None(该 n 就失败)."""
    Tn = all_tilings(n)
    Tn1 = all_tilings(n + 1)
    Cn1 = set(cells2(n + 1))
    produced = {}
    for t in Tn:
        covered = set()
        kept = []
        for d in t:
            a, b = sorted(d)
            if (a[0] + a[1]) % 2 == 0:
                blk, wht = a, b
            else:
                blk, wht = b, a
            di, dj = table[opair_index(blk, wht)]
            na = (a[0] + di, a[1] + dj)
            nb = (b[0] + di, b[1] + dj)
            nd = frozenset((na, nb))
            if na not in Cn1 or nb not in Cn1:
                return None
            if nd & covered:
                return None
            kept.append(nd)
            covered |= set(nd)
        holes = set(cells2(n + 1)) - covered
        sols = exact_cover_2x2(holes)
        good = [s for s in sols if len(s) == n + 1]
        if len(good) != 1:
            return None
        for ft in fill_tilings(good[0]):
            full = frozenset(kept) | ft
            produced[full] = produced.get(full, 0) + 1
    if set(produced) != set(Tn1):
        return False
    if any(v != 1 for v in produced.values()):
        return False
    return True


def main():
    realized = set()
    for (i, j) in cells2(4):
        for di, dj in ((1, 0), (0, 1)):
            a, b = (i, j), (i + di, j + dj)
            if (a[0] + a[1]) % 2 == 0:
                realized.add(opair_index(a, b))
    realized = sorted(realized)
    print("realized ordered pairs:", realized)
    sys.stdout.flush()
    cnt = 0
    winners = []
    for combo in itertools.product(range(5), repeat=len(realized)):
        table = [None] * 16
        for idx, dv in zip(realized, combo):
            table[idx] = DIRS4[dv]
        cnt += 1
        if run(1, table) is True:
            r2 = run(2, table)
            if r2 is True:
                winners.append(combo)
                print("WINNER", combo)
                sys.stdout.flush()
    print("tested", cnt, "winners", len(winners))
    for combo in winners:
        table = [None] * 16
        for idx, dv in zip(realized, combo):
            table[idx] = DIRS4[dv]
        print("n=3 check", combo, run(3, table))


if __name__ == "__main__":
    main()
