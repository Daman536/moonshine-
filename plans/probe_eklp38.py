# -*- coding: utf-8 -*-
r"""
probe_eklp38: 诊断 n=4 下 4 个完全无解铺法.

已知 (probe_eklp37): n=4 center-out 失败 48 个, 其中 44 个可通过逐块自由选 delta 修复,
4 个完全无解 — 它们唯一的卡死块都是中心块 ((-1,-1),(-1,0),(0,-1),(0,0)).
所以障碍在自由 domino 的碰撞或孔洞结构.

本 probe 对每个无解铺法打印:
  1) 全部 domino 及各自 swap 移动;
  2) 自由 domino 像之间的碰撞 (哪几个 domino 的像重叠);
  3) 对 5 个 pair 选项 (stay + 4 对角), pair 像与自由像的碰撞 + 孔洞结构.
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


CANDS = [(0, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def center_out_fn(blk):
    i0 = min(x[0] for x in blk)
    j0 = min(x[1] for x in blk)
    return (1 if i0 + 0.5 > 0 else -1, 1 if j0 + 0.5 > 0 else -1)


def main():
    n = 4
    Tn = all_tilings(n)
    Cn1 = set(cells2(n + 1))
    hopeless = []
    for t in Tn:
        pairs = find_stuck_pairs(t, n)
        stuck = set()
        for d1, d2, blk in pairs:
            stuck.add(d1)
            stuck.add(d2)
        moved = [move_domino(d, swap_move(d, n)) for d in sorted(t, key=sorted) if d not in stuck]
        for d1, d2, blk in pairs:
            mv = center_out_fn(blk)
            moved.append(move_domino(d1, mv))
            moved.append(move_domino(d2, mv))
        cells = []
        for d in moved:
            cells.extend(d)
        okc = len(cells) == len(set(cells)) and set(cells) <= Cn1
        if okc:
            holes = Cn1 - set(cells)
            sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
            okc = len(sols) == 1
        if not okc:
            # 检查是否无解 (联合枚举)
            good_any = False
            free_moved = [move_domino(d, swap_move(d, n)) for d in sorted(t, key=sorted) if d not in stuck]
            for combo in itertools.product(CANDS, repeat=len(pairs)):
                mv2 = list(free_moved)
                for (dd1, dd2, blk), mv in zip(pairs, combo):
                    mv2.append(move_domino(dd1, mv))
                    mv2.append(move_domino(dd2, mv))
                cs = []
                for d in mv2:
                    cs.extend(d)
                if len(cs) != len(set(cs)) or not set(cs) <= Cn1:
                    continue
                holes = Cn1 - set(cs)
                sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
                if len(sols) == 1:
                    good_any = True
                    break
            if not good_any:
                hopeless.append(t)

    print(u"n=4 完全无解铺法数: %d" % len(hopeless))
    print()
    for ti, t in enumerate(hopeless):
        doms = sorted(t, key=sorted)
        pairs = find_stuck_pairs(t, n)
        stuck = set()
        for d1, d2, blk in pairs:
            stuck.add(d1)
            stuck.add(d2)
        print(u"=== 无解铺法 #%d (domino 数 %d) ===" % (ti, len(doms)))
        movemap = {}
        for d in doms:
            mv = swap_move(d, n)
            movemap[d] = move_domino(d, mv)
            tag = u"卡死" if d in stuck else u"自由"
            print(u"  %s %s -> %s (mv=%s)" % (tag, sorted(d), sorted(movemap[d]), mv))
        # 链结构: d 的像是另一个 domino?
        domset = set(doms)
        print(u"  链: ", end=u"")
        chains = []
        visited = set()
        for d in doms:
            if d in visited:
                continue
            chain = [d]
            visited.add(d)
            cur = d
            while movemap[cur] in domset and movemap[cur] not in visited:
                cur = movemap[cur]
                chain.append(cur)
                visited.add(cur)
            chains.append(chain)
        for ch in chains:
            print(u"%s(长%d) " % (u"->".join(u"D%d" % doms.index(x) for x in ch), len(ch)), end=u"")
        print()
        # 自由像碰撞
        free_moved = [(d, movemap[d]) for d in doms if d not in stuck]
        cellmap = {}
        for d, im in free_moved:
            for c in im:
                cellmap.setdefault(c, []).append(d)
        coll = {c: ds for c, ds in cellmap.items() if len(ds) > 1}
        print(u"  自由像碰撞格: %s" % {c: [doms.index(d) for d in ds] for c, ds in sorted(coll.items())})
        # 越界检查
        oob = set()
        for d, im in free_moved:
            for c in im:
                if c not in Cn1:
                    oob.add(c)
        print(u"  自由像越界格: %s" % sorted(oob))
        # 每个 pair 选项
        for mv in CANDS:
            d1, d2, blk = pairs[0]
            pim = [move_domino(d1, mv), move_domino(d2, mv)]
            allcells = []
            for _, im in free_moved:
                allcells.extend(im)
            for im in pim:
                allcells.extend(im)
            cs = set(allcells)
            ncoll = len(allcells) - len(cs)
            oob2 = len([c for c in allcells if c not in Cn1])
            holes = Cn1 - cs
            sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
            print(u"  pair mv=%s: 碰撞格=%d 越界=%d 孔洞=%d 2x2解=%d 孔洞=%s" % (
                mv, ncoll, oob2, len(holes), len(sols), sorted(holes) if len(holes) <= 24 else u"..."))
        print()


if __name__ == "__main__":
    main()
