# -*- coding: utf-8 -*-
"""
dbg_eklp20: 对指定铺法 (含骨牌 [(-1,-1),(-1,0)]) 枚举全部合法动作组合,
打印每个组合, 检查 probe_eklp19 强制表的自洽性.
"""
import itertools


def cells2(n):
    out = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                out.append((i, j))
    return out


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

T = [frozenset((( -1, -1), (-1, 0))),
     frozenset(((-1, 1), (0, 1))),
     frozenset(((1, -1), (1, 0))),
     frozenset(((0, -1), (0, 0))),
     frozenset(((-1, -2), (0, -2))),
     frozenset(((-2, -1), (-2, 0)))]


def main():
    n = 2
    Cn1 = set(cells2(n + 1))
    doms = sorted(T, key=sorted)
    valid = []

    def rec(idx, covered, acts):
        if idx == len(doms):
            holes = Cn1 - covered
            sols = exact_cover_2x2(holes)
            good = [s for s in sols if len(s) == n + 1]
            if len(good) == 1:
                valid.append((dict(acts), holes, good[0]))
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
    print("合法组合数 =", len(valid))
    for acts, holes, part in valid:
        print("---")
        for d in doms:
            print("  %s -> %s" % (sorted(d), acts[d]))
        print("  洞(%d格): %s" % (len(holes), sorted(holes)))
        print("  剖分块数:", len(part))


if __name__ == "__main__":
    main()
