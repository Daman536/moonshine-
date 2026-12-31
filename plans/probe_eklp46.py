# -*- coding: utf-8 -*-
r"""
probe_eklp46: 经典 EKLP 垂直滑动规则 (perpendicular slide) — 从未被完整测试!

规则: H domino {(i,j),(i+1,j)} 滑动 (0, a*sign(j+0.5));
      V domino {(i,j),(i,j+1)} 滑动 (b*sign(i+0.5), 0).
      a,b ∈ {+1,-1}: outward(+1)=远离中心 / inward(-1)=朝向中心.
      (sign 永不为 0: j+0.5, i+0.5 是半整数.)

该规则的优点:
  - n=1 时与已验证的 swap 映射完全一致 (手工核对过);
  - 数学上不存在 2-cycle 卡死对 (相邻平行 domino 交换需要 cy1>0 且 cy2<0, 矛盾).

验证 n=1..4: 像无碰撞且在 AD(n+1) 内, 孔洞 = n+1 个不交 2x2 块, 全局双射.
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


def perp_move(d, a, b):
    """H domino -> (0, a*sign(cy)); V domino -> (b*sign(cx), 0)."""
    (p, q) = sorted(d)
    if p[1] == q[1]:  # H
        cy = p[1] + 0.5
        return (0, a if cy > 0 else -a)
    else:  # V
        cx = p[0] + 0.5
        return (b if cx > 0 else -b, 0)


def slide_and_check(t, n, Cn1, a, b):
    moved = [move_domino(d, perp_move(d, a, b)) for d in t]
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


def verify(n, a, b):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    n_legal = 0
    n_holes_ok = 0
    for t in Tn:
        ok, hok, imgs = slide_and_check(t, n, Cn1, a, b)
        if ok:
            n_legal += 1
        if hok:
            n_holes_ok += 1
            all_imgs.extend(imgs)
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    return len(Tn), n_legal, n_holes_ok, len(all_imgs), len(uniq), len(Tn1), bijective


def main():
    for a in (1, -1):
        for b in (1, -1):
            print(u"=== 垂直滑动 a=%d (H), b=%d (V) ===" % (a, b))
            for n in (1, 2, 3, 4):
                nt, nl, nh, ni, nu, ne, bij = verify(n, a, b)
                print(u"n=%d: 铺法=%d 合法=%d 孔洞对=%d 像=%d 去重=%d 期望=%d 双射=%s" % (
                    n, nt, nl, nh, ni, nu, ne, bij))
            print()


if __name__ == "__main__":
    main()
