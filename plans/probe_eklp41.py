# -*- coding: utf-8 -*-
r"""
probe_eklp41: 对角滑动规则 (经典 EKLP 方向) — 所有 domino 整体平移一个对角步.

规则 (无删除, 全体 domino 刚性平移):
  R5a: delta = (sign(cx), sign(cy))  向外 (按 domino 中心的象限)
  R5b: delta = (-sign(cx), -sign(cy)) 向内
  R5c: delta = (sign(cx), -sign(cy)) / R5d: (-sign(cx), sign(cy))  (旋转混合, 对照)
其中 domino 中心 = 两格坐标平均, 是半整数, 永不在轴上, sign 无歧义.

检查 n=1..4: 像无碰撞, 在 AD(n+1) 内, 孔洞 = n+1 个不交 2x2 块, 全局双射.
黑格保持黑格 (对角平移保持 (i+j) 奇偶).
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


def diag_move(d, n, mode):
    (a, b) = sorted(d)
    cx = (a[0] + b[0]) / 2.0
    cy = (a[1] + b[1]) / 2.0
    sx = 1 if cx > 0 else -1
    sy = 1 if cy > 0 else -1
    if mode == "R5a":
        return (sx, sy)
    if mode == "R5b":
        return (-sx, -sy)
    if mode == "R5c":
        return (sx, -sy)
    if mode == "R5d":
        return (-sx, sy)
    raise ValueError(mode)


def slide_and_check(t, n, Cn1, mode):
    moved = [move_domino(d, diag_move(d, n, mode)) for d in t]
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


def verify(n, mode):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    n_legal = 0
    n_holes_ok = 0
    for t in Tn:
        ok, hok, imgs = slide_and_check(t, n, Cn1, mode)
        if ok:
            n_legal += 1
        if hok:
            n_holes_ok += 1
            all_imgs.extend(imgs)
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    return len(Tn), n_legal, n_holes_ok, len(all_imgs), len(uniq), len(Tn1), bijective


def main():
    for mode in ("R5a", "R5b", "R5c", "R5d"):
        print(u"=== 规则 %s (对角滑动) ===" % mode)
        for n in (1, 2, 3, 4):
            nt, nl, nh, ni, nu, ne, bij = verify(n, mode)
            print(u"n=%d: 铺法=%d 合法=%d 孔洞对=%d 像=%d 去重=%d 期望=%d 双射=%s" % (
                n, nt, nl, nh, ni, nu, ne, bij))
        print()


if __name__ == "__main__":
    main()
