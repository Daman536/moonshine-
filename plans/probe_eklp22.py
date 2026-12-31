# -*- coding: utf-8 -*-
"""
probe_eklp22: 用全局双射约束确定 #2/#5 的真实滑动组合.

步骤:
  1) 枚举 n=2 每个铺法的全部合法动作组合 (9 动作框架, dbg_eklp21 已给出:
     #0,#1,#3,#4,#6,#7 唯一; #2,#5 各 8 个);
  2) 对每个组合计算 8 个填充像 (3 块 x 2 填法);
  3) 强制铺法用唯一组合; 对 #2,#5 枚举 8x8 组合对, 检验 64 个像是否
     两两不同且恰为 T_3 (全局双射);
  4) 打印可行的组合对及对应动作.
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


def valid_combos(n, t):
    Cn1 = set(cells2(n + 1))
    doms = sorted(t, key=sorted)
    out = []

    def rec(idx, covered, acts):
        if idx == len(doms):
            holes = Cn1 - covered
            sols = exact_cover_2x2(holes)
            good = [s for s in sols if len(s) == n + 1]
            if len(good) == 1:
                out.append((dict(acts), good[0]))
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
    return out


def images_of(kept, blocks):
    """kept: list of domino-frozensets; blocks: frozenset of 4-cell blocks.
    Each block gets BOTH its dominoes (2 ways to tile a 2x2)."""
    opts = []
    for blk in sorted(blocks, key=sorted):
        (i, j) = min(blk)
        opts.append([[frozenset(((i, j), (i + 1, j))),
                      frozenset(((i, j + 1), (i + 1, j + 1)))],
                     [frozenset(((i, j), (i, j + 1))),
                      frozenset(((i + 1, j), (i + 1, j + 1)))]])
    outs = []
    for combo in itertools.product(*opts):
        tiling = frozenset(kept) | frozenset(itertools.chain(*combo))
        outs.append(tiling)
    return outs


def main():
    n = 2
    T3 = set(all_tilings(3))
    T2 = all_tilings(2)
    print("|T3| =", len(T3))
    combo_data = []
    for ti, t in enumerate(T2):
        cs = valid_combos(n, t)
        print("铺法 #%d: %d 个组合" % (ti, len(cs)))
        combo_data.append(cs)
    # 强制铺法的像
    forced_imgs = set()
    for ti, cs in enumerate(combo_data):
        if len(cs) != 1:
            continue
        acts, blocks = cs[0]
        t = T2[ti]
        kept = []
        for d in sorted(t, key=sorted):
            a, b = sorted(d)
            mv = acts[d]
            kept.append(frozenset(((a[0] + mv[0], a[1] + mv[1]),
                                   (b[0] + mv[0], b[1] + mv[1]))))
        imgs = images_of(kept, blocks)
        print("铺法 #%d 像 %d 个" % (ti, len(imgs)))
        for im in imgs:
            if im in forced_imgs:
                print("  !! 强制铺法像重复", ti)
            forced_imgs.add(im)
    print("强制像总数(去重) =", len(forced_imgs))
    # #2 与 #5
    i2 = [ti for ti in range(8) if len(combo_data[ti]) == 8]
    print("自由铺法索引:", i2)
    cA = combo_data[i2[0]]
    cB = combo_data[i2[1]]
    sols = []
    for ia, (actsA, blocksA) in enumerate(cA):
        tA = T2[i2[0]]
        keptA = []
        for d in sorted(tA, key=sorted):
            a, b = sorted(d)
            mv = actsA[d]
            keptA.append(frozenset(((a[0] + mv[0], a[1] + mv[1]),
                                    (b[0] + mv[0], b[1] + mv[1]))))
        imgsA = images_of(keptA, blocksA)
        if any(im in forced_imgs for im in imgsA):
            continue
        for ib, (actsB, blocksB) in enumerate(cB):
            tB = T2[i2[1]]
            keptB = []
            for d in sorted(tB, key=sorted):
                a, b = sorted(d)
                mv = actsB[d]
                keptB.append(frozenset(((a[0] + mv[0], a[1] + mv[1]),
                                        (b[0] + mv[0], b[1] + mv[1]))))
            imgsB = images_of(keptB, blocksB)
            if any(im in forced_imgs for im in imgsB):
                continue
            if set(imgsA) & set(imgsB):
                continue
            tot = forced_imgs | set(imgsA) | set(imgsB)
            if len(tot) == 64 and tot == T3:
                sols.append((ia, ib))
                print("可行组合对: #%d combo%d, #%d combo%d" % (i2[0], ia, i2[1], ib))
                print("  #%d combo%d 动作: %s" % (i2[0], ia,
                      {tuple(sorted(d)): mv for d, mv in sorted(actsA.items(), key=lambda kv: sorted(kv[0]))}))
                print("  #%d combo%d 动作: %s" % (i2[1], ib,
                      {tuple(sorted(d)): mv for d, mv in sorted(actsB.items(), key=lambda kv: sorted(kv[0]))}))
    print("可行对总数 =", len(sols))


if __name__ == "__main__":
    main()
