# -*- coding: utf-8 -*-
"""
dbg_eklp21: 全量打印 n=1,2 每个铺法的全部合法动作组合
(9 动作, 无删除, 界内, 不重叠, 洞恰有唯一 (n+1)-块 2x2 剖分).
用于人工分析真正的确定性规则.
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


MOVES = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1),
         (1, 1), (1, -1), (-1, 1), (-1, -1))


def dump(n):
    Tn = all_tilings(n)
    Cn1 = set(cells2(n + 1))
    for ti, t in enumerate(Tn):
        doms = sorted(t, key=sorted)
        valid = []

        def rec(idx, covered, acts):
            if idx == len(doms):
                holes = Cn1 - covered
                sols = exact_cover_2x2(holes)
                good = [s for s in sols if len(s) == n + 1]
                if len(good) == 1:
                    valid.append(dict(acts))
                return
            d = doms[idx]
            a, b = sorted(d)
            for mv in MOVES:
                na = (a[0] + mv[0], a[1] + mv[1])
                nb = (b[0] + mv[0], b[1] + mv[1])
                if na not in Cn1 or nb not in Cn1:
                    continue
                nd = frozenset((na, nb))
                if nd & covered:
                    continue
                acts[d] = mv
                rec(idx + 1, covered | set(nd), acts)
                del acts[d]

        rec(0, set(), {})
        print("铺法 #%d 合法组合数=%d" % (ti, len(valid)))
        for ci, acts in enumerate(valid):
            s = ", ".join("%s->%s" % (sorted(d), acts[d]) for d in doms)
            print("  组合%d: %s" % (ci, s))
        print()


def main():
    dump(1)
    dump(2)


if __name__ == "__main__":
    main()
