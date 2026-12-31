# -*- coding: utf-8 -*-
r"""
probe_eklp49: 经典 EKLP — 对角滑动 + 删除滑出者 + 2x2 填充.

规则: 每 domino 取其黑格 (i,j) (black = (i+j+n) even) 或白格为参照,
移动 mv = (sx(i), sy(j)), sx(x)=+1 if x>0 else -1 if x<0 else s0 (x=0 时 tie-break).
像 ⊄ AD(n+1) 的 domino 被 删除 (滑出).
剩余像无碰撞; 孔洞 = 恰 n+1 个不交 2x2 块; 每块 2 种平行填充 → 2^(n+1) 像;
全局双射 T(n) -> T(n+1).

8 个变体: (ref ∈ {black, white}) × (s0_x ∈ {±1}) × (s0_y ∈ {±1}).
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


def diag_rule(d, n, ref, s0x, s0y):
    """mv = (sx(i), sy(j)) 用参照格 (i,j); 返回 mv."""
    blk = None
    wht = None
    for c in d:
        if (c[0] + c[1] + n) % 2 == 0:
            blk = c
        else:
            wht = c
    (i, j) = blk if ref == "black" else wht

    def s(x, s0):
        if x > 0:
            return 1
        if x < 0:
            return -1
        return s0

    return (s(i, s0x), s(j, s0y))


def slide_and_check(t, n, Cn1, ref, s0x, s0y):
    deleted = []
    moved = []
    for d in t:
        mv = diag_rule(d, n, ref, s0x, s0y)
        img = move_domino(d, mv)
        if img <= Cn1:
            moved.append(img)
        else:
            deleted.append((sorted(d), mv, sorted(img)))
    cells = []
    for d in moved:
        cells.extend(d)
    if len(cells) != len(set(cells)):
        return False, False, None, deleted
    holes = Cn1 - set(cells)
    sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    if len(sols) != 1:
        return True, False, None, deleted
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
    return True, True, outs, deleted


def verify(n, ref, s0x, s0y, verbose=False):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    n_legal = 0
    n_holes_ok = 0
    for t in Tn:
        ok, hok, imgs, deleted = slide_and_check(t, n, Cn1, ref, s0x, s0y)
        if ok:
            n_legal += 1
        if hok:
            n_holes_ok += 1
            all_imgs.extend(imgs)
        elif verbose and n <= 2:
            print(u"    铺法 %s: 删除=%s" % (
                [sorted(d) for d in sorted(t, key=sorted)], deleted))
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    return len(Tn), n_legal, n_holes_ok, len(all_imgs), len(uniq), len(Tn1), bijective


def main():
    for ref in ("black", "white"):
        for s0x in (1, -1):
            for s0y in (1, -1):
                print(u"=== EKLP ref=%s s0x=%+d s0y=%+d ===" % (ref, s0x, s0y))
                good = True
                for n in (1, 2, 3, 4):
                    nt, nl, nh, ni, nu, ne, bij = verify(n, ref, s0x, s0y,
                                                         verbose=(n <= 2))
                    print(u"n=%d: 铺法=%d 合法=%d 孔洞对=%d 像=%d 去重=%d 期望=%d 双射=%s" % (
                        n, nt, nl, nh, ni, nu, ne, bij))
                    if not bij:
                        good = False
                print(u"  ==> %s" % (u"全部通过!" if good else u"失败"))
                print()


if __name__ == "__main__":
    main()
