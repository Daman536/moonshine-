# -*- coding: utf-8 -*-
"""
probe_eklp19: 提取每个 (位置, 朝向) 骨牌在所有合法动作组合中的动作集合.

框架 (计数论证确定, 无删除):
  - 每个骨牌动作 ∈ {不动, E, W, N, S};
  - 滑后全部在 AD(n+1) 内且不重叠;
  - 洞恰有唯一剖分为 (n+1) 个不交 2x2 块.

输出: n=1,2 时每个骨牌 (按排序后的两格坐标) 的动作集合.
若每个骨牌动作集合都唯一 -> 存在纯位置确定性规则.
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


MOVES = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1))


def dom_actions(n):
    """返回 dict: domino(frozenset) -> set(actions)."""
    Tn = all_tilings(n)
    Cn1 = set(cells2(n + 1))
    acts_map = {}

    for t in Tn:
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
        for va in valid:
            for d, mv in va.items():
                acts_map.setdefault(d, set()).add(mv)
    return acts_map


def main():
    for n in (1, 2):
        am = dom_actions(n)
        print("n=%d: 骨牌位置数=%d" % (n, len(am)))
        amb = all(len(v) == 1 for v in am.values())
        print("  全部唯一: %s" % amb)
        for d in sorted(am, key=sorted):
            print("  %s: %s" % (sorted(d), sorted(am[d])))
        print()


if __name__ == "__main__":
    main()
