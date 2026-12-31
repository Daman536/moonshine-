# -*- coding: utf-8 -*-
r"""
probe_eklp55: swap 规则 + 固定棋盘染色 (关键修正!).

之前所有 swap 探针用 (i+j+n)%2 — 染色相位随 n 变化, 这不是合法的
"洗牌" (两个 diamond 共享同一格点 lattice, 染色必须固定).

真规则候选: 固定 black = (i+j) odd (或 even), mv = (Δy, Δx),
Δ = 白格 - 黑格. n=1 手工验证: black=(i+j) odd 时
  H domino {(-1,-1),(0,-1)}: black=(0,-1), Δ=(-1,0), mv=(0,-1) 向南=向外 ✓
  V domino {(-1,-1),(-1,0)}: black=(-1,0), Δ=(0,-1), mv=(-1,0) 向西=向外 ✓
即 n=1 的映射与已验证的外向垂直滑动一致!

验证 n=1..4, 两种固定相位 (odd/even).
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


def move_domino(d, mv):
    return frozenset(((a[0] + mv[0], a[1] + mv[1]) for a in d))


def fixed_swap_mv(d, phase):
    """black = (i+j) % 2 == phase; mv = (wht_y - blk_y, wht_x - blk_x)."""
    blk = None
    wht = None
    for c in d:
        if (c[0] + c[1]) % 2 == phase:
            blk = c
        else:
            wht = c
    return (wht[1] - blk[1], wht[0] - blk[0])


def slide_and_check(t, n, Cn1, phase):
    moved = [move_domino(d, fixed_swap_mv(d, phase)) for d in t]
    cells = []
    for d in moved:
        cells.extend(d)
    if len(cells) != len(set(cells)) or not set(cells) <= Cn1:
        return False, False, None
    holes = Cn1 - set(cells)
    sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    if len(sols) != 1:
        return True, False, None
    blocks = sols[0]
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
    return True, True, outs


def verify(n, phase):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    n_legal = 0
    n_holes_ok = 0
    for t in Tn:
        ok, hok, imgs = slide_and_check(t, n, Cn1, phase)
        if ok:
            n_legal += 1
        if hok:
            n_holes_ok += 1
            all_imgs.extend(imgs)
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    return len(Tn), n_legal, n_holes_ok, len(all_imgs), len(uniq), len(Tn1), bijective


def main():
    for phase in (1, 0):
        phName = u"black=(i+j) odd" if phase == 1 else u"black=(i+j) even"
        print(u"=== 固定染色 swap: %s ===" % phName)
        for n in (1, 2, 3, 4, 5):
            nt, nl, nh, ni, nu, ne, bij = verify(n, phase)
            print(u"n=%d: 铺法=%d 合法=%d 孔洞对=%d 像=%d 去重=%d 期望=%d 双射=%s" % (
                n, nt, nl, nh, ni, nu, ne, bij))
        print()


if __name__ == "__main__":
    main()
