# -*- coding: utf-8 -*-
"""
probe_eklp32: n=4 失败细节 + 逐卡死块可行 delta 枚举, 寻找 delta 的位置规则.

步骤:
  1) n=4, outward delta: 统计不合法铺法与原因 (重叠/出界/孔洞划分不唯一);
  2) 对不合法铺法, 逐对枚举 delta (4^k), 找出使铺法合法的 delta 组合;
  3) 汇总每个卡死块位置的可 行 delta 集合, 与 outward/by-block-parity 对照;
  4) 用修正后的规则重验 n=4 全局双射.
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
    mv = {d: swap_move(d, n) for d in doms}
    moved = {d: move_domino(d, mv[d]) for d in doms}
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


def try_move(free_moved, stuck_pairs, deltas, Cn1):
    """deltas: list of (dx,dy) per stuck pair. 返回 (ok, moved)."""
    moved = list(free_moved)
    for (d1, d2, blk), delta in zip(stuck_pairs, deltas):
        moved.append(move_domino(d1, delta))
        moved.append(move_domino(d2, delta))
    cells = []
    for d in moved:
        cells.extend(d)
    if len(cells) != len(set(cells)):
        return False, moved
    if not set(cells) <= Cn1:
        return False, moved
    holes = Cn1 - set(cells)
    sols = exact_cover_2x2(holes)
    good = [s for s in sols if len(s) == 5]
    if len(good) != 1:
        return False, moved
    return True, moved


def outward(blk):
    i0 = min(x[0] for x in blk)
    j0 = min(x[1] for x in blk)
    cx, cy = i0 + 1, j0 + 1  # 2x2 块中心的整数近似 (中心在 i0+1, j0+1 处的格点意义)
    # 用块中心 (i0+1, j0+1)? 实际中心 (i0+1.5? no: 块覆盖 i0..i0+1, j0..j0+1, 中心 (i0+1, j0+1)? 
    # 块 cells: (i0,j0),(i0+1,j0),(i0,j0+1),(i0+1,j0+1); 中心 = (i0+1, j0+1)
    dx = 1 if i0 + 1 > 0 else (-1 if i0 + 1 < 0 else 1)
    dy = 1 if j0 + 1 > 0 else (-1 if j0 + 1 < 0 else 1)
    return (dx, dy)


def main():
    n = 4
    Cn1 = set(cells2(n + 1))
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    print(u"n=4: |T_4|=%d" % len(Tn))
    fail_reason = {"overlap": 0, "out": 0, "partition": 0, "ok": 0}
    block_deltas = {}
    for ti, t in enumerate(Tn):
        doms = sorted(t, key=sorted)
        pairs = find_stuck_pairs(t, n)
        stuck = set()
        for d1, d2, blk in pairs:
            stuck.add(d1)
            stuck.add(d2)
        free_moved = [move_domino(d, swap_move(d, n)) for d in doms if d not in stuck]
        ok, _ = try_move(free_moved, pairs, [outward(blk) for _, _, blk in pairs], Cn1)
        if ok:
            fail_reason["ok"] += 1
            continue
        # 枚举 delta
        feas = []
        for choice in itertools.product((1, -1), repeat=2 * len(pairs)):
            deltas = [(choice[2 * k], choice[2 * k + 1]) for k in range(len(pairs))]
            ok2, moved = try_move(free_moved, pairs, deltas, Cn1)
            if ok2:
                feas.append(deltas)
        if not feas:
            # 原因判定
            moved0 = list(free_moved)
            for (d1, d2, blk) in pairs:
                moved0.append(move_domino(d1, outward(blk)))
                moved0.append(move_domino(d2, outward(blk)))
            cells = []
            for d in moved0:
                cells.extend(d)
            if len(cells) != len(set(cells)):
                fail_reason["overlap"] += 1
            elif not set(cells) <= Cn1:
                fail_reason["out"] += 1
            else:
                fail_reason["partition"] += 1
            if ti < 5 or fail_reason["overlap"] + fail_reason["out"] + fail_reason["partition"] <= 5:
                print(u"  铺法 #%d (%d 卡死块): 无可行 delta" % (ti, len(pairs)))
                for d1, d2, blk in pairs:
                    print(u"    块 %s outward=%s" % (tuple(sorted(blk)), outward(blk)))
            continue
        for k, (d1, d2, blk) in enumerate(pairs):
            key = tuple(sorted(blk))
            block_deltas.setdefault(key, set())
            for deltas in feas:
                block_deltas[key].add(deltas[k])
    print(u"结果统计:", fail_reason)
    print(u"逐块可行 delta:")
    for blk in sorted(block_deltas):
        od = outward(frozenset(blk))
        i0 = blk[0][0]
        j0 = blk[0][1]
        print(u"  块 %s: outward=%s 可行=%s" % (blk, od, sorted(block_deltas[blk])))


if __name__ == "__main__":
    main()
