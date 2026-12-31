# -*- coding: utf-8 -*-
r"""
probe_eklp53: 垂直滑动 + 删除滑出者 + 任意块数 2x2 填充 (经典 EKLP 完整版).

probe_eklp46 的错误: 要求孔洞 = 恰 n+1 个 2x2 块 (即 d=0 无删除).
真 EKLP: 滑出 AD(n+1) 的 domino 被 删除, 孔洞 = n+1+d/2 个块 (d=删除数).

规则 (outward): H domino {(i,j),(i+1,j)} 滑 (0, +1) if j+0.5>0 else (0,-1);
                V domino {(i,j),(i,j+1)} 滑 (+1,0) if i+0.5>0 else (-1,0).
像 ⊄ AD(n+1) -> 删除. 剩余像无碰撞. 孔洞被不交 2x2 块精确覆盖 (任意块数 m),
每块 2 种平行填充 -> 2^m 像. 全局双射 T(n) -> T(n+1).

同时测 inward 变体作对照.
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


def perp_move(d, s):
    """s=+1 outward, s=-1 inward."""
    (p, q) = sorted(d)
    if p[1] == q[1]:  # H
        cy = p[1] + 0.5
        return (0, s if cy > 0 else -s)
    else:  # V
        cx = p[0] + 0.5
        return (s if cx > 0 else -s, 0)


def slide_and_check(t, n, Cn1, s):
    deleted = 0
    moved = []
    for d in t:
        img = frozenset(((a[0] + perp_move(d, s)[0],
                          a[1] + perp_move(d, s)[1]) for a in d))
        if img <= Cn1:
            moved.append(img)
        else:
            deleted += 1
    cells = []
    for d in moved:
        cells.extend(d)
    if len(cells) != len(set(cells)):
        return False, False, None, deleted
    holes = Cn1 - set(cells)
    sols = exact_cover_2x2(holes)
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
    for fills in itertools.product(*opts):
        outs.append(frozenset(moved) | frozenset(itertools.chain(*fills)))
    return True, True, outs, deleted


def verify(n, s, verbose=False):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    n_legal = 0
    n_holes_ok = 0
    dels = set()
    for t in Tn:
        ok, hok, imgs, deleted = slide_and_check(t, n, Cn1, s)
        if ok:
            n_legal += 1
        dels.add(deleted)
        if hok:
            n_holes_ok += 1
            all_imgs.extend(imgs)
        elif verbose:
            print(u"    失败铺法 %s (删除=%d)" % (
                [sorted(d) for d in sorted(t, key=sorted)], deleted))
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    return len(Tn), n_legal, n_holes_ok, len(all_imgs), len(uniq), len(Tn1), bijective, sorted(dels)


def main():
    for s in (1, -1):
        print(u"=== 垂直滑动+删除 s=%+d (%s) ===" % (
            s, u"outward" if s == 1 else u"inward"))
        for n in (1, 2, 3, 4):
            nt, nl, nh, ni, nu, ne, bij, dels = verify(n, s, verbose=(n <= 2))
            print(u"n=%d: 铺法=%d 合法=%d 孔洞对=%d 像=%d 去重=%d 期望=%d 双射=%s 删除数取值=%s" % (
                n, nt, nl, nh, ni, nu, ne, bij, dels))
        print()


if __name__ == "__main__":
    main()
