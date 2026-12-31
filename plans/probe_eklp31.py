# -*- coding: utf-8 -*-
"""
probe_eklp31: swap 规则 + 卡死对 (2-循环) 对角修正 — 系统验证.

已确立 (probe_eklp22/23/25 综合):
  - 自由 domino: mv = swap(w-b), 黑格 = (i+j+n) 偶 (相位随 n 翻转);
  - 卡死对: 相邻平行 domino 对, 各自 swap 后互换成 2-循环
    (等价地: 二者构成 2x2 块且黑格在同一条对角线上);
  - n=2: 卡死块只有中心块, delta 四个全局选择 (1,1),(1,-1),(-1,1),(-1,-1) 都给出双射.

本 probe:
  1) 对 n=2,3 的每个铺法: swap 滑动 -> 找 2-循环对 -> 每对独立选 delta;
  2) 检验: 移动后无重叠、都在 AD_{n+1}、孔洞唯一划分 n+1 个 2x2 块;
  3) 全局: 2^(n+1)*|T_n| 个像两两不同且恰为 T_{n+1};
  4) 对每个卡死块记录可行的 delta 集合, 找 delta 的位置规则
     (候选: 朝原点 / 背离原点 / 按块坐标 parity).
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
    """返回 [(domA, domB, block2x2), ...]: swap 后互为对方原位的 domino 对."""
    doms = sorted(t, key=sorted)
    mv = {d: swap_move(d, n) for d in doms}
    moved = {d: move_domino(d, mv[d]) for d in doms}
    pos = {}
    for d in doms:
        pos[frozenset(d)] = d
    pairs = []
    used = set()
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


def slide_with_delta(t, n, delta_fn):
    """delta_fn(blk) -> (dx,dy). 返回 moved list 或 None."""
    doms = sorted(t, key=sorted)
    pairs = find_stuck_pairs(t, n)
    stuck_doms = set()
    for d1, d2, blk in pairs:
        stuck_doms.add(d1)
        stuck_doms.add(d2)
    moved = []
    for d in doms:
        if d in stuck_doms:
            continue
        moved.append(move_domino(d, swap_move(d, n)))
    for d1, d2, blk in pairs:
        delta = delta_fn(blk)
        moved.append(move_domino(d1, delta))
        moved.append(move_domino(d2, delta))
    return moved, pairs


def check_and_images(moved, n, Cn1):
    cells = []
    for d in moved:
        cells.extend(d)
    if len(cells) != len(set(cells)):
        return None
    if not set(cells) <= Cn1:
        return None
    holes = Cn1 - set(cells)
    sols = exact_cover_2x2(holes)
    good = [s for s in sols if len(s) == n + 1]
    if len(good) != 1:
        return None
    blocks = good[0]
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


DELTA_FNS = {
    "inward": lambda blk: (
        1 if min(x[0] for x in blk) + 1 <= 0 else -1,  # cx<=0 -> +1
        1 if min(x[1] for x in blk) + 1 <= 0 else -1),
    "outward": lambda blk: (
        -1 if min(x[0] for x in blk) + 1 <= 0 else 1,
        -1 if min(x[1] for x in blk) + 1 <= 0 else 1),
    "all(1,1)": lambda blk: (1, 1),
    "all(1,-1)": lambda blk: (1, -1),
    "all(-1,1)": lambda blk: (-1, 1),
    "all(-1,-1)": lambda blk: (-1, -1),
    "by-block-parity": lambda blk: (
        1 if (min(x[0] for x in blk) // 2) % 2 == 0 else -1,
        1 if (min(x[1] for x in blk) // 2) % 2 == 0 else -1),
}


def verify(n, delta_name, delta_fn, verbose=False):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    ok = True
    stuck_info = {}
    for ti, t in enumerate(Tn):
        moved, pairs = slide_with_delta(t, n, delta_fn)
        if moved is None:
            ok = False
            continue
        imgs = check_and_images(moved, n, Cn1)
        if imgs is None:
            if verbose:
                print(u"  铺法 #%d: 不合法 (%d 个卡死对)" % (ti, len(pairs)))
            ok = False
            continue
        for d1, d2, blk in pairs:
            key = tuple(sorted(blk))
            stuck_info.setdefault(key, set())
            # 记录该块实际使用的 delta
            stuck_info[key].add(delta_fn(blk))
        all_imgs.extend(imgs)
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    if verbose:
        print(u"n=%d [%s]: 合法=%s 像=%d 去重=%d 双射=%s 卡死块数=%d" %
              (n, delta_name, ok, len(all_imgs), len(uniq), bijective, len(stuck_info)))
    return ok and bijective, stuck_info


def main():
    # n=4 -> 5 终极验证 (outward delta, 确定性规则)
    ok4, info4 = verify(4, "outward", DELTA_FNS["outward"], verbose=False)
    print(u"n=4 [outward]: %s" % ("PASS" if ok4 else "FAIL"))
    if not ok4:
        for name, fn in DELTA_FNS.items():
            ok2, info2 = verify(2, name, fn)
            print(u"n=2 [%s]: %s" % (name, "PASS" if ok2 else "FAIL"))
    print()
    # n=3: 逐个 delta 测试
    for name, fn in DELTA_FNS.items():
        ok3, info3 = verify(3, name, fn, verbose=True)
        print(u"n=3 [%s]: %s" % (name, "PASS" if ok3 else "FAIL"))
    # 收集 n=3 每个卡死块的可行 delta (逐块独立枚举)
    print()
    print(u"=== n=3 逐卡死块可行 delta 枚举 ===")
    T3 = all_tilings(3)
    Cn1 = set(cells2(4))
    T4 = set(all_tilings(4))
    block_deltas = {}
    for ti, t in enumerate(T3):
        pairs = find_stuck_pairs(t, 3)
        if not pairs:
            continue
        doms = sorted(t, key=sorted)
        stuck = set()
        for d1, d2, blk in pairs:
            stuck.add(d1)
            stuck.add(d2)
        free_moved = [move_domino(d, swap_move(d, 3)) for d in doms if d not in stuck]
        for choice in itertools.product((1, -1), repeat=2 * len(pairs)):
            moved = list(free_moved)
            for k, (d1, d2, blk) in enumerate(pairs):
                delta = (choice[2 * k], choice[2 * k + 1])
                moved.append(move_domino(d1, delta))
                moved.append(move_domino(d2, delta))
            imgs = check_and_images(moved, 3, Cn1)
            if imgs is not None and set(imgs) <= T4:
                for k, (d1, d2, blk) in enumerate(pairs):
                    key = tuple(sorted(blk))
                    block_deltas.setdefault(key, set()).add((choice[2 * k], choice[2 * k + 1]))
    for blk in sorted(block_deltas):
        print(u"  卡死块 %s: 可行 delta %s" % (blk, sorted(block_deltas[blk])))


if __name__ == "__main__":
    main()
