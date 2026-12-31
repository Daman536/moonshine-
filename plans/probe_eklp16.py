# -*- coding: utf-8 -*-
"""
probe_eklp16: 检验 "向外滑动" 规则 (无停留, 无删除).

规则:
  竖牌 (同 x): x >= 0 -> 东移; x < 0 -> 西移
  横牌 (同 y): y >= 0 -> 北移; y < 0 -> 南移

验证:
  (a) 对 n=1..3 的每个铺法, 规则给出的动作必须与 probe_eklp13 式的强制枚举一致
      (即: 该动作属于该铺法的合法动作集);
  (b) 全流程: 滑动后全部落入 AD(n+1), 无重叠, 洞有唯一 (n+1)-块 2x2 剖分,
      填充像集 == AD(n+1) 全体铺法, 全局单射.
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
    cs_set = set(cs)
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


def forced_assignments(t, Cn1, nblocks):
    """对铺法 t 枚举全部合法动作组合, 返回 (唯一动作 dict, 动作组合数)."""
    doms = sorted(t, key=lambda d: sorted(d))
    out = {}

    def rec(idx, placed, acts):
        if idx == len(doms):
            holes = Cn1 - placed
            sols = exact_cover_2x2(holes)
            if any(len(s) == nblocks for s in sols):
                for k, v in acts.items():
                    if k in out and out[k] != v:
                        pass
                out.update(acts)
            return
        d = doms[idx]
        a, b = sorted(d)
        for mv in MOVES:
            na = (a[0] + mv[0], a[1] + mv[1])
            nb = (b[0] + mv[0], b[1] + mv[1])
            if na not in Cn1 or nb not in Cn1:
                continue
            nd = frozenset((na, nb))
            if nd & placed:
                continue
            na2 = dict(acts)
            na2[d] = mv
            rec(idx + 1, placed | set(nd), na2)

    rec(0, set(), {})
    if not out:
        return None, 0
    return out, len(out)


def outward(d):
    a, b = sorted(d)
    if a[0] == b[0]:
        return (1, 0) if a[0] >= 0 else (-1, 0)
    else:
        return (0, 1) if a[1] >= 0 else (0, -1)


def run(n):
    Tn = all_tilings(n)
    Tn1 = all_tilings(n + 1)
    Cn1 = set(cells2(n + 1))
    ok = True
    # (a) 与强制数据一致
    bad_forced = 0
    for t in Tn:
        acts, cnt = forced_assignments(t, Cn1, n + 1)
        if acts is None:
            bad_forced += 1
            continue
        for d, mv in acts.items():
            if mv != (0, 0) and outward(d) != mv:
                bad_forced += 1
                break
    # (b) 全流程
    produced = {}
    fail = None
    for t in Tn:
        covered = set()
        kept = []
        for d in t:
            a, b = sorted(d)
            mv = outward(d)
            na = (a[0] + mv[0], a[1] + mv[1])
            nb = (b[0] + mv[0], b[1] + mv[1])
            if na not in Cn1 or nb not in Cn1:
                fail = "出界 dom=%s" % (sorted(d),)
                break
            nd = frozenset((na, nb))
            if nd & covered:
                fail = "重叠 dom=%s mv=%s" % (sorted(d), mv)
                break
            kept.append(nd)
            covered |= set(nd)
        if fail:
            break
        holes = Cn1 - covered
        sols = exact_cover_2x2(holes)
        good = [s for s in sols if len(s) == n + 1]
        if len(good) != 1:
            fail = "洞切法数=%d 洞=%d格" % (len(good), len(holes))
            break
        for combo in itertools.product(*[
                [frozenset(((min(b)[0], min(b)[1]), (min(b)[0] + 1, min(b)[1]))),
                 frozenset(((min(b)[0], min(b)[1]), (min(b)[0], min(b)[1] + 1)))]
                for b in sorted(good[0])]):
            full = frozenset(kept) | frozenset().union(*combo)
            produced[full] = produced.get(full, 0) + 1
    cover = (not fail) and set(produced) == set(Tn1)
    inj = (not fail) and all(v == 1 for v in produced.values())
    print("n=%d->%d: 强制违例铺法数=%d/%d" % (n, n + 1, bad_forced, len(Tn)))
    if fail:
        print("  失败 -- %s" % fail)
        ok = False
    else:
        print("  像=%d/%d 覆盖=%s 全局单射=%s" % (len(produced), len(Tn1), cover, inj))
        ok = cover and inj
    return ok and bad_forced == 0


def main():
    all_ok = True
    for n in (1, 2, 3):
        if not run(n):
            all_ok = False
    print()
    print("==== 总结 ====")
    print("全部通过" if all_ok else "存在失败")


if __name__ == "__main__":
    main()
