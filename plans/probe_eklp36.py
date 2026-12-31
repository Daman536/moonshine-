# -*- coding: utf-8 -*-
r"""
probe_eklp36: 卡死对处理方式系统排查 — swap + 卡死对 {停留/对角} 逐块枚举.

已确立: 自由 domino 用 swap(w-b), 黑格=(i+j+n)偶 (n=1..3 全过, n=4 卡死块处理出错).

本 probe:
  1) 模式 "stay": 卡死对不动 (mv=(0,0)). 验证 n=1..4 全局双射;
  2) 模式 "per-block": 对 n=4 每个失败铺法, 逐块从 {stay, 4 对角} 枚举,
     求每块可行集, 找位置规则;
  3) 模式 "hybrid": 卡死对沿块中心方向 (probe_eklp33 规则) 但中心块用 stay.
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


def slide_and_check(t, n, Cn1, stuck_mv_fn):
    """stuck_mv_fn(blk) -> mv for the pair. 返回 (ok, imgs)."""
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
        mv = stuck_mv_fn(blk)
        moved.append(move_domino(d1, mv))
        moved.append(move_domino(d2, mv))
    cells = []
    for d in moved:
        cells.extend(d)
    if len(cells) != len(set(cells)) or not set(cells) <= Cn1:
        return False, None
    holes = Cn1 - set(cells)
    sols = exact_cover_2x2(holes)
    good = [s for s in sols if len(s) == n + 1]
    if len(good) != 1:
        return False, None
    return True, images_of(moved, good[0])


def stay_fn(blk):
    return (0, 0)


def center_out_fn(blk):
    i0 = min(x[0] for x in blk)
    j0 = min(x[1] for x in blk)
    return (1 if i0 + 0.5 > 0 else -1, 1 if j0 + 0.5 > 0 else -1)


def verify(n, stuck_mv_fn):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    ok = True
    for ti, t in enumerate(Tn):
        good, imgs = slide_and_check(t, n, Cn1, stuck_mv_fn)
        if not good:
            ok = False
            continue
        all_imgs.extend(imgs)
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    return ok, len(all_imgs), len(uniq), len(Tn1), bijective


def main():
    print(u"=== 模式 stay (卡死对不动) ===")
    for n in (1, 2, 3, 4):
        ok, ni, nu, ne, bij = verify(n, stay_fn)
        print(u"n=%d: 合法=%s 像=%d 去重=%d 期望=%d 双射=%s" % (n, ok, ni, nu, ne, bij))
    print()
    print(u"=== 模式 center-out (probe_eklp33) 对照 ===")
    for n in (1, 2, 3, 4):
        ok, ni, nu, ne, bij = verify(n, center_out_fn)
        print(u"n=%d: 合法=%s 像=%d 去重=%d 期望=%d 双射=%s" % (n, ok, ni, nu, ne, bij))


if __name__ == "__main__":
    main()
