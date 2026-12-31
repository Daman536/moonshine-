# -*- coding: utf-8 -*-
"""
probe_eklp20: 用 probe_eklp19 的"逐位置唯一动作表"跑全流程双射验证.

流程:
  1) 对 n 阶所有铺法枚举合法动作组合 (9 动作, 无删除, 界内, 不重叠,
     洞恰有唯一 (n+1)-块 2x2 剖分), 聚合出每个骨牌位置的唯一动作表;
  2) 用该表对每个铺法滑牌 -> 洞 -> 每块 2 种填法;
  3) 验证: 像 = AD(n+1) 全体铺法, 每个恰一次 (全局双射).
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


def build_table(n):
    Tn = all_tilings(n)
    Cn1 = set(cells2(n + 1))
    acts_map = {}
    total_cfg = 0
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
        total_cfg += len(valid)
        for va in valid:
            for d, mv in va.items():
                acts_map.setdefault(d, set()).add(mv)
    uniq = all(len(v) == 1 for v in acts_map.values())
    table = {d: next(iter(v)) for d, v in acts_map.items()} if uniq else None
    return table, uniq, total_cfg


def run_with_table(n, table):
    Tn = all_tilings(n)
    Tn1 = all_tilings(n + 1)
    Cn1 = set(cells2(n + 1))
    produced = {}
    for t in Tn:
        covered = set()
        kept = []
        for d in t:
            a, b = sorted(d)
            mv = table[d]
            nd = frozenset(((a[0] + mv[0], a[1] + mv[1]),
                            (b[0] + mv[0], b[1] + mv[1])))
            if not nd <= Cn1:
                return "出界"
            if nd & covered:
                return "重叠"
            kept.append(nd)
            covered |= set(nd)
        holes = Cn1 - covered
        sols = exact_cover_2x2(holes)
        good = [s for s in sols if len(s) == n + 1]
        if len(good) != 1:
            return "洞切法数=%d" % len(good)
        blocks = sorted(good[0])
        opts = []
        for blk in blocks:
            (i, j) = min(blk)
            opts.append([frozenset(((i, j), (i + 1, j))),
                         frozenset(((i, j), (i, j + 1)))])
        for combo in itertools.product(*opts):
            full = frozenset(kept) | frozenset().union(*combo)
            produced[full] = produced.get(full, 0) + 1
    cover = set(produced) == set(Tn1)
    inj = all(v == 1 for v in produced.values())
    return "像=%d/%d 覆盖=%s 全局单射=%s" % (len(produced), len(Tn1), cover, inj)


def main():
    for n in (1, 2):
        table, uniq, cfg = build_table(n)
        print("n=%d->%d: 合法组合总数=%d 位置数=%d 全部唯一=%s"
              % (n, n + 1, cfg, len(table) if table else -1, uniq))
        if not uniq:
            print("  动作表不唯一, 跳过")
            continue
        r = run_with_table(n, table)
        print("  双射验证: %s" % r)
        print()


if __name__ == "__main__":
    main()
