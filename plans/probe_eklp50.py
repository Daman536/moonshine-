# -*- coding: utf-8 -*-
r"""
probe_eklp50: n=2 自由组合搜索 — 修正孔洞判据.

关键修正: 经典 EKLP 允许删除 domino (移除 + 滑出边界), 此时
孔洞 = m 个不交 2x2 块, m = (n+1) + d/2, d = 被删 domino 数.
旧探针要求 m = n+1 (即 d=0), 过严!

搜索: 每铺法每 domino 独立选 {9 刚性移动} ∪ {DEL},
要求: 像无碰撞, 像 ⊆ AD(3), 孔洞 = 某个不交 2x2 块精确覆盖 (任意块数).
输出每铺法的合法组合数, 每 domino 选项集, m 分布, 以及组合样本.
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


def domino_class(d):
    (p, q) = sorted(d)
    ori = "H" if p[1] == q[1] else "V"
    return (ori, p[0], p[1])


def search_tiling(t, n, Cn1):
    """带回溯的搜索: 每 domino 选 9 移动之一或 DEL; 剪枝: 碰撞/越界."""
    doms = sorted(t, key=sorted)
    # 每 domino 的候选像
    cand = []
    for d in doms:
        opts = []
        for mv in MOVES:
            img = frozenset((a[0] + mv[0], a[1] + mv[1]) for a in d)
            if img <= Cn1:
                opts.append((mv, img))
        opts.append(("DEL", None))
        cand.append(opts)

    valid = []

    def rec(k, used, combo):
        if k == len(doms):
            holes = Cn1 - used
            sols = exact_cover_2x2(holes)
            if len(sols) >= 1:
                valid.append((tuple(combo), sols[0]))
            return
        for mv, img in cand[k]:
            if img is None:
                rec(k + 1, used, combo + ["DEL"])
            elif not (img & used):
                rec(k + 1, used | img, combo + [mv])

    rec(0, frozenset(), [])
    return doms, valid


def main():
    n = 2
    Tn = all_tilings(n)
    Cn1 = set(cells2(n + 1))
    print(u"=== n=%d -> n+1, 自由组合搜索 (9 moves + DEL, 任意块数) ===" % n)
    total_imgs = 0
    for t in Tn:
        doms, valid = search_tiling(t, n, Cn1)
        ms = sorted(set(len(v[1]) for v in valid))
        print(u"铺法 %s: 合法组合=%d 块数m取值=%s" % (
            [sorted(d) for d in doms], len(valid), ms))
        for k, d in enumerate(doms):
            opts = []
            for v in valid:
                o = v[0][k]
                if o not in opts:
                    opts.append(o)
            print(u"   domino %s (cls=%s): 选项 %s" % (
                sorted(d), domino_class(d), opts))
        total_imgs += sum(2 ** len(v[1]) for v in valid)
        print(u"   该铺法贡献像数 = %d" % sum(2 ** len(v[1]) for v in valid))
        print()
    print(u"总像数(含重复计数) = %d, 期望 64" % total_imgs)


if __name__ == "__main__":
    main()
