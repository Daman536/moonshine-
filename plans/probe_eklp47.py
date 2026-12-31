# -*- coding: utf-8 -*-
r"""
probe_eklp47: n=2 自由组合搜索 — 每 domino 可选 9 种刚性移动 或 DELETE(删除).

背景: 垂直滑动 (probe_eklp46) n=1 双射但 n=2 只有 2/8 铺法产生正确孔洞结构.
真 EKLP 有"删除朝外 domino"阶段. 本探针穷举: 每个铺法的每个 domino 独立选
{9 moves} ∪ {DEL}, 找出所有使孔洞 = 恰好 n+1 个不交 2x2 块的组合.

输出: 每铺法的合法组合数 + 每 domino 类别 (朝向, 位置) 的选项统计,
用于推断确定性规则 (删除哪些, 移动哪些).
"""
import itertools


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


MOVES = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]
OPTIONS = MOVES + ["DEL"]


def domino_class(d):
    (p, q) = sorted(d)
    if p[1] == q[1]:
        ori = "H"
    else:
        ori = "V"
    return (ori, p[0], p[1])


def search_tiling(t, n, Cn1):
    """返回所有合法组合 (每 domino 的选项元组), 使孔洞 = 恰 n+1 个不交 2x2 块."""
    doms = sorted(t, key=sorted)
    valid = []
    for combo in itertools.product(OPTIONS, repeat=len(doms)):
        cells = []
        ok = True
        for d, opt in zip(doms, combo):
            if opt == "DEL":
                continue
            for (a, b) in d:
                cells.append((a + opt[0], b + opt[1]))
        if len(cells) != len(set(cells)) or not set(cells) <= Cn1:
            continue
        holes = Cn1 - set(cells)
        sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
        if len(sols) == 1:
            valid.append((combo, sols[0]))
    return doms, valid


def main():
    for n in (1, 2):
        Tn = all_tilings(n)
        Cn1 = set(cells2(n + 1))
        print(u"=== n=%d -> n+1, 每铺法自由组合搜索 (9 moves + DEL) ===" % n)
        for t in Tn:
            doms, valid = search_tiling(t, n, Cn1)
            print(u"铺法 %s: 合法组合=%d" % (
                [sorted(d) for d in doms], len(valid)))
            # 统计每个 domino 位置上出现过的选项
            for k, d in enumerate(doms):
                opts = sorted(set(v[0][k] for v in valid))
                print(u"   domino %s (cls=%s): 选项 %s" % (
                    sorted(d), domino_class(d), opts))
            if n == 1:
                # 打印组合详情
                for combo, blocks in valid[:8]:
                    print(u"   combo=%s blocks=%s" % (
                        combo, [sorted(b) for b in sorted(blocks, key=sorted)]))
            print()
        print()


if __name__ == "__main__":
    main()
