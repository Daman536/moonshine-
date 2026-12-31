# -*- coding: utf-8 -*-
"""
probe_eklp33: 最终规则验证 — swap + 卡死对沿 "块中心方向" 对角外移.

规则 (probe_eklp31/32 综合):
  1) 自由 domino: mv = swap(w-b), 黑格 = (i+j+n) 偶;
  2) 卡死对 (swap 后互为对方原位的相邻平行 domino 对, 构成 2x2 块):
     两 domino 整体沿 delta = (sign(cx), sign(cy)) 移动,
     块中心 (cx, cy) = (i0 + 0.5, j0 + 0.5), sign(x) = 1 if x > 0 else -1
     (注意: 中心块 cx=cy=-0.5 -> delta=(-1,-1), 修正了 probe_eklp31 的 outward bug).

验证 n=1..4: 每铺法滑动合法 (无重叠、在 AD_{n+1}、孔洞唯一划分 n+1 个 2x2 块),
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
    a, b = sorted(d)
    if (a[0] + a[1] + n) % 2 == 0:
        blk, wht = a, b
    else:
        blk, wht = b, a
    return (wht[1] - blk[1], wht[0] - blk[0])


def move_domino(d, mv):
    return frozenset(((a[0] + mv[0], a[1] + mv[1]) for a in d))


def find_stuck_pairs(t, n):
    doms = sorted(t, key=sorted)
    moved = {d: move_domino(d, swap_move(d, n)) for d in doms}
    pairs = []
    for i in range(len(doms)):
        for j in range(i + 1, len(doms)):
            d1, d2 = doms[i], doms[j]
            if moved[d1] == d2 and moved[d2] == d1:
                allc = d1 | d2
                i0 = min(x[0] for x in allc)
                j0 = min(x[1] for x in allc)
                blk = frozenset(((i0, j0), (i0 + 1, j0), (i0, j0 + 1), (i0 + 1, j0 + 1)))
                if allc == blk and len(allc) == 4:
                    pairs.append((d1, d2, blk))
    return pairs


def delta_of(blk):
    i0 = min(x[0] for x in blk)
    j0 = min(x[1] for x in blk)
    dx = 1 if i0 + 0.5 > 0 else -1
    dy = 1 if j0 + 0.5 > 0 else -1
    return (dx, dy)


def images_of(moved, blocks):
    opts = []
    for blk in sorted(blocks, key=sorted):
        (i, j) = min(blk)
        opts.append([[frozenset(((i, j), (i + 1, j))),
                      frozenset(((i, j + 1), (i + 1, j + 1)))],
                     [frozenset(((i, j), (i, j + 1))),
                      frozenset(((i + 1, j), (i + 1, j + 1)))]])
    outs = []
    for combo in itertools.product(*opts):
        outs.append(frozenset(moved) | frozenset(itertools.chain(*combo)))
    return outs


def verify(n):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    ok = True
    for ti, t in enumerate(Tn):
        doms = sorted(t, key=sorted)
        pairs = find_stuck_pairs(t, n)
        stuck = set()
        for d1, d2, blk in pairs:
            stuck.add(d1)
            stuck.add(d2)
        moved = []
        for d in doms:
            if d in stuck:
                continue
            moved.append(move_domino(d, swap_move(d, n)))
        for d1, d2, blk in pairs:
            delta = delta_of(blk)
            moved.append(move_domino(d1, delta))
            moved.append(move_domino(d2, delta))
        cells = []
        for d in moved:
            cells.extend(d)
        if len(cells) != len(set(cells)) or not set(cells) <= Cn1:
            print(u"  铺法 #%d: 移动非法" % ti)
            ok = False
            continue
        holes = Cn1 - set(cells)
        sols = exact_cover_2x2(holes)
        good = [s for s in sols if len(s) == n + 1]
        if len(good) != 1:
            print(u"  铺法 #%d: 孔洞划分数 = %d" % (ti, len(good)))
            ok = False
            continue
        all_imgs.extend(images_of(moved, good[0]))
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    print(u"n=%d -> %d: 合法=%s 像=%d 去重=%d 期望=%d 全局双射=%s" %
          (n, n + 1, ok, len(all_imgs), len(uniq), len(Tn1), bijective))
    return ok and bijective


def main():
    results = []
    for n in (1, 2, 3, 4):
        results.append(verify(n))
    print(u"总结: " + ", ".join("n=%d %s" % (n, "PASS" if r else "FAIL")
                                for n, r in zip((1, 2, 3, 4), results)))
    if all(results):
        print(u"最终规则 (n=1..4 全部验证):")
        print(u"  1) 自由 domino: 黑格=(i+j+n)偶, mv=swap(白-黑) [白东->北,白北->东,白西->南,白南->西]")
        print(u"  2) 卡死对 (swap 后互换的相邻平行对, 2x2 块): 整体沿块中心方向对角移动")
        print(u"     delta=(sign(cx),sign(cy)), (cx,cy)=(i0+0.5,j0+0.5)")
        print(u"  3) 孔洞 = AD_{n+1}\\头部, 恰为 n+1 个 2x2 块; 每块 2 填法 -> 2^(n+1) 像; 全局双射")


if __name__ == "__main__":
    main()
