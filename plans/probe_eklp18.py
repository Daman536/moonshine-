# -*- coding: utf-8 -*-
"""
probe_eklp18: 穷举 有序颜色对 -> 4 正方向 的映射 (4^8 = 65536), 允许删除.

框架 (真 EKLP 结构):
  - 每个骨牌按其有序颜色对指定的方向平移一格 (4 正方向);
  - 平移后出 AD(n+1) 的骨牌被删除;
  - 剩余骨牌不得重叠;
  - 洞必须恰有唯一剖分为不交 2x2 块 (块数 = n+1+D/2, D=删除数, 须为偶数);
  - 每块 2 种填法; 全局: (铺法, 填法) -> AD(n+1) 铺法 必须是双射.
"""
import itertools
import sys


def cells2(n):
    out = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                out.append((i, j))
    return out


def all_tilings(n):
    cs = cells2(n)
    res = []

    def rec(rem, cur):
        if not rem:
            res.append(frozenset(cur))
            return
        a = min(rem)
        for di, dj in ((1, 0), (0, 1)):
            b = (a[0] + di, a[1] + dj)
            if b in rem:
                rec(rem - {a, b}, cur | {frozenset((a, b))})

    rec(frozenset(cs), frozenset())
    return res


def exact_cover_2x2(holes):
    hs = set(holes)
    blocks = []
    for (i, j) in holes:
        if (i + 1, j) in hs and (i, j + 1) in hs and (i + 1, j + 1) in hs:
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


DIRS4 = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))


def opair_index(d):
    a, b = sorted(d)
    if (a[0] + a[1]) % 2 == 0:
        blk, wht = a, b
    else:
        blk, wht = b, a
    return (blk[0] % 2) * 2 + (blk[1] % 2), (wht[0] % 2) * 2 + (wht[1] % 2)


# realized ordered pairs (from probe_eklp17): (0,1),(0,2),(3,1),(3,2) -> idx 1,2,14,13
REALIZED = [(0, 1), (0, 2), (3, 1), (3, 2)]
# 顺序: 先按 (blk,wht) 字典序
REALIZED = sorted(REALIZED)


def run(n, table):
    """table: dict opair -> (di,dj). 返回 True / False / None(结构性失败)."""
    Tn1 = all_tilings(n + 1)
    Cn1 = set(cells2(n + 1))
    produced = {}
    for t in all_tilings(n):
        covered = set()
        kept = []
        for d in t:
            p = opair_index(d)
            di, dj = table[p]
            nd = frozenset((a[0] + di, a[1] + dj) for a in d)
            if all(c in Cn1 for c in nd):
                if nd & covered:
                    return None
                kept.append(nd)
                covered |= set(nd)
        holes = Cn1 - covered
        sols = exact_cover_2x2(holes)
        if len(sols) != 1:
            return None
        blocks = sorted(sols[0])
        opts = []
        for b in blocks:
            (i, j) = min(b)
            opts.append([frozenset(((i, j), (i + 1, j))),
                         frozenset(((i, j), (i, j + 1)))])
        for combo in itertools.product(*opts):
            full = frozenset(kept) | frozenset().union(*combo)
            produced[full] = produced.get(full, 0) + 1
    if set(produced) != set(Tn1):
        return False
    if any(v != 1 for v in produced.values()):
        return False
    return True


def main():
    cnt = 0
    winners = []
    for combo in itertools.product(range(5), repeat=4):
        table = {}
        for p, dv in zip(REALIZED, combo):
            table[p] = DIRS4[dv]
        cnt += 1
        r1 = run(1, table)
        if r1 is not True:
            continue
        r2 = run(2, table)
        if r2 is True:
            winners.append(combo)
            print("WINNER", combo, table)
            sys.stdout.flush()
    print("tested", cnt, "n=1,n=2 winners", len(winners))
    for combo in winners:
        table = {}
        for p, dv in zip(REALIZED, combo):
            table[p] = DIRS4[dv]
        r3 = run(3, table)
        print("n=3 check", combo, "->", r3)


if __name__ == "__main__":
    main()
