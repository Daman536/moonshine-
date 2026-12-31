# -*- coding: utf-8 -*-
r"""
probe_eklp56: swap 规则 + 边界删除 (经典 EKLP 式完整规则).

规则 (确定性):
  1. 每 domino: 黑格 b = ((i+j+n) % 2 == 0), mv = (wht_y - blk_y, wht_x - blk_x).
  2. 像 = domino + mv. 若像 ⊄ AD(n+1): 该 domino 被删除 (滑出边界).
  3. 剩余像必须两两无碰撞.
  4. 孔洞 = AD(n+1) \ 像格, 必须被 不交 2x2 块精确覆盖 (块数 m = n+1+d/2, d=删除数).
  5. 每块 2 种平行填充 -> 2^m 个像.
  6. 全局双射: 计数 = |T(n+1)| 且集合相等.

同时测: (a) n-染色 swap (主候选, n=1 时=已验证外向垂直滑动);
        (b) 固定染色 black=(i+j) odd 的 swap 作对照.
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


def swap_mv(d, color_mode, n):
    """color_mode='n': black=(i+j+n)%2==0; 'fixed': black=(i+j)%2==1."""
    blk = None
    wht = None
    for c in d:
        p = (c[0] + c[1] + n) % 2 if color_mode == "n" else (c[0] + c[1]) % 2
        if p == 0:
            blk = c
        else:
            wht = c
    return (wht[1] - blk[1], wht[0] - blk[0])


def slide_and_check(t, n, Cn1, color_mode):
    deleted = []
    moved = []
    for d in t:
        mv = swap_mv(d, color_mode, n)
        img = frozenset(((a[0] + mv[0], a[1] + mv[1]) for a in d))
        if img <= Cn1:
            moved.append(img)
        else:
            deleted.append(sorted(d))
    cells = []
    for d in moved:
        cells.extend(d)
    if len(cells) != len(set(cells)):
        return False, False, None, len(deleted)
    holes = Cn1 - set(cells)
    sols = exact_cover_2x2(holes)
    if len(sols) != 1:
        return True, False, None, len(deleted)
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
    return True, True, outs, len(deleted)


def verify(n, color_mode, verbose=False):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    n_legal = 0
    n_holes_ok = 0
    del_dist = {}
    for t in Tn:
        ok, hok, imgs, ndel = slide_and_check(t, n, Cn1, color_mode)
        if ok:
            n_legal += 1
        del_dist[ndel] = del_dist.get(ndel, 0) + 1
        if hok:
            n_holes_ok += 1
            all_imgs.extend(imgs)
        elif verbose and n <= 2:
            print(u"    失败铺法 %s (删除=%d)" % (
                [sorted(d) for d in sorted(t, key=sorted)], ndel))
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    return (len(Tn), n_legal, n_holes_ok, len(all_imgs), len(uniq), len(Tn1),
            bijective, sorted(del_dist.items()))


def main():
    for color_mode in ("n", "fixed"):
        print(u"=== swap + 边界删除, color_mode=%s ===" % color_mode)
        for n in (1, 2, 3, 4):
            nt, nl, nh, ni, nu, ne, bij, dd = verify(n, color_mode, verbose=True)
            print(u"n=%d: 铺法=%d 合法=%d 孔洞对=%d 像=%d 去重=%d 期望=%d 双射=%s 删除分布=%s" % (
                n, nt, nl, nh, ni, nu, ne, bij, dd))
        print()


if __name__ == "__main__":
    main()
