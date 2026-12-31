# -*- coding: utf-8 -*-
"""
probe_eklp28: 组合规则全量验证 — swap 规则 + 卡死对外移.

规则:
  1) 黑格 = (i+j+n) 偶 (probe_eklp25: n=1 全过, n=2 6/8 铺法过);
  2) 自由 domino: mv = swap(w - b) (白在黑东->北, 北->东, 西->南, 南->西);
  3) 卡死对: 两平行相邻 domino 的 swap 动作互相碰撞 (移动后重叠) 时,
     两 domino 作为整体沿对角线 δ = (sign(cx), sign(cy)) 移动,
     其中 (cx,cy) 为两 domino 共同覆盖的 2x2 块中心 (半整数).

验证 n=1..4: 每铺法滑动后无重叠、都在 AD_{n+1}、孔洞唯一划分 n+1 块 2x2,
全局 2^(n+1)*|T_n| 个像两两不同且恰为 T_{n+1}.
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


def swap_move(d, n):
    """自由 domino 的滑动向量: mv = swap(w-b), 黑格=(i+j+n)偶."""
    a, b = sorted(d)
    if (a[0] + a[1] + n) % 2 == 0:
        blk, wht = a, b
    else:
        blk, wht = b, a
    return (wht[1] - blk[1], wht[0] - blk[0])


def move_domino(d, mv):
    return frozenset(((a[0] + mv[0], a[1] + mv[1]) for a in d))


def slide_tiling(t, n):
    """返回 (moved list, ok). 自由 domino 用 swap; 碰撞对整体外移."""
    doms = sorted(t, key=sorted)
    base = [swap_move(d, n) for d in doms]
    moved = [move_domino(d, mv) for d, mv in zip(doms, base)]
    # 检测碰撞
    cellcount = {}
    for k, m in enumerate(moved):
        for c in m:
            cellcount[c] = cellcount.get(c, 0) + 1
    if max(cellcount.values()) <= 1:
        return moved, True
    # 找碰撞对: 两 domino 移动后共享格
    pos = {}
    for k, m in enumerate(moved):
        for c in m:
            pos.setdefault(c, []).append(k)
    pairs = set()
    for c, ks in pos.items():
        if len(ks) > 1:
            for x in range(len(ks)):
                for y in range(x + 1, len(ks)):
                    pairs.add((min(ks[x], ks[y]), max(ks[x], ks[y])))
    # 每个碰撞对必须是平行相邻 (共同构成 2x2)
    out = list(moved)
    for (k1, k2) in sorted(pairs):
        d1, d2 = doms[k1], doms[k2]
        if d1 & d2:
            return None, False
        allcells = d1 | d2
        if len(allcells) != 4:
            return None, False
        # 检查是 2x2 且平行
        a, b = sorted(d1)
        c, e = sorted(d2)
        if not ((a[1] == b[1] and c[1] == e[1] and a[1] == c[1]) or
                (a[0] == b[0] and c[0] == e[0] and a[0] == c[0])):
            return None, False
        i0 = min(x[0] for x in allcells)
        j0 = min(x[1] for x in allcells)
        expect = frozenset(((i0, j0), (i0 + 1, j0), (i0, j0 + 1), (i0 + 1, j0 + 1)))
        if allcells != expect:
            return None, False
        # 外移对角线
        cx, cy = i0 + 0.5, j0 + 0.5
        dx = 1 if cx > 0 else (-1 if cx < 0 else 1)
        dy = 1 if cy > 0 else (-1 if cy < 0 else 1)
        delta = (dx, dy)
        out[k1] = move_domino(d1, delta)
        out[k2] = move_domino(d2, delta)
    return out, True


def images_of(kept, blocks):
    opts = []
    for blk in sorted(blocks, key=sorted):
        (i, j) = min(blk)
        opts.append([[frozenset(((i, j), (i + 1, j))),
                      frozenset(((i, j + 1), (i + 1, j + 1)))],
                     [frozenset(((i, j), (i, j + 1))),
                      frozenset(((i + 1, j), (i + 1, j + 1)))]])
    outs = []
    for combo in itertools.product(*opts):
        outs.append(frozenset(kept) | frozenset(itertools.chain(*combo)))
    return outs


def verify(n):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    print(u"=== n=%d -> %d: |T_%d|=%d, 期望像 %d, |T_%d|=%d" %
          (n, n + 1, n, len(Tn), 2 ** (n + 1) * len(Tn), n + 1, len(Tn1)))
    all_imgs = []
    ok = True
    for ti, t in enumerate(Tn):
        moved, good = slide_tiling(t, n)
        if not good:
            print(u"  铺法 #%d: 滑动非法 (碰撞对不是 2x2 平行对)" % ti)
            ok = False
            continue
        cells = []
        for d in moved:
            cells.extend(d)
        if len(cells) != len(set(cells)):
            print(u"  铺法 #%d: 滑动后仍重叠!" % ti)
            ok = False
            continue
        if not set(cells) <= Cn1:
            print(u"  铺法 #%d: 滑出 AD_%d!" % (ti, n + 1))
            ok = False
            continue
        holes = Cn1 - set(cells)
        sols = exact_cover_2x2(holes)
        goodb = [s for s in sols if len(s) == n + 1]
        if len(goodb) != 1:
            print(u"  铺法 #%d: 孔洞划分数 = %d (应为 1)" % (ti, len(goodb)))
            ok = False
            continue
        all_imgs.extend(images_of(moved, goodb[0]))
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    print(u"  每铺法合法: %s | 像总数=%d 去重=%d | 全局双射: %s" %
          (ok, len(all_imgs), len(uniq), bijective))
    return ok and bijective


def main():
    results = []
    for n in (1, 2, 3):
        results.append(verify(n))
    print(u"总结: " + ", ".join("n=%d %s" % (n, "PASS" if r else "FAIL")
                                for n, r in zip((1, 2, 3), results)))


if __name__ == "__main__":
    main()
