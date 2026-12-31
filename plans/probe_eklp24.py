# -*- coding: utf-8 -*-
"""
probe_eklp24: 直接实现推导出的 EKLP 滑动规则并全量验证双射.

规则 (由 probe_eklp23 的 6 个强制铺法动作表手工拟合, 16 个 domino 实例零矛盾):
  黑格 b = (i+j) 偶的格; 白格 w 为另一格. 滑动向量 d = swap(w - b):
    w 在 b 东边 (w-b=(1,0))  -> 北 (0,1)
    w 在 b 北边 (w-b=(0,1))  -> 东 (1,0)
    w 在 b 西边 (w-b=(-1,0)) -> 南 (0,-1)
    w 在 b 南边 (w-b=(0,-1)) -> 西 (-1,0)
  即: 白格在黑格东侧则向北滑, 白格在黑格北侧则向东滑, 以此类推.

验证:
  对 n = 1,2,3: 对 T_n 的每个铺法 t,
    1) 按规则滑动每个 domino;
    2) 检查滑动后 domino 两两不重叠且都落在 AD_{n+1};
    3) 检查孔洞恰有唯一划分成 n+1 个 2x2 块;
    4) 收集 2^(n+1) 个填充像;
    5) 检查所有像两两不同且并集恰为 T_{n+1} (全局双射).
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


def slide_domino(d):
    """d: frozenset of 2 cells. Returns moved domino via the EKLP rule."""
    a, b = sorted(d)
    # 黑格: i+j 偶
    if (a[0] + a[1]) % 2 == 0:
        blk, wht = a, b
    else:
        blk, wht = b, a
    dx, dy = wht[0] - blk[0], wht[1] - blk[1]
    # d = swap(w - b)
    mv = (dy, dx)
    return frozenset(((blk[0] + mv[0], blk[1] + mv[1]),
                      (wht[0] + mv[0], wht[1] + mv[1])))


def images_of(kept, blocks):
    """kept: list of moved dominoes; blocks: frozenset of 4-cell 2x2 blocks.
    Returns the 2^(n+1) filled tilings (each block filled with 2 dominoes)."""
    opts = []
    for blk in sorted(blocks, key=sorted):
        (i, j) = min(blk)
        opts.append([[frozenset(((i, j), (i + 1, j))),
                      frozenset(((i, j + 1), (i + 1, j + 1)))],
                     [frozenset(((i, j), (i, j + 1))),
                      frozenset(((i + 1, j), (i + 1, j + 1)))]])
    outs = []
    for combo in itertools.product(*opts):
        outs.append(frozenset(kept) | frozenset(itertools.chain(*combo)))
    return outs


def verify(n):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    print(u"=== n=%d -> %d: |T_%d|=%d, |T_%d|=%d (期望 %d)" %
          (n, n + 1, n, len(Tn), n + 1, len(Tn1), 2 ** (n + 1) * len(Tn)))
    all_imgs = []
    ok = True
    for ti, t in enumerate(Tn):
        moved = [slide_domino(d) for d in t]
        # 无重叠
        cells = []
        for d in moved:
            cells.extend(d)
        if len(cells) != len(set(cells)):
            print(u"  铺法 #%d: 滑动后重叠!" % ti)
            ok = False
            continue
        if not set(cells) <= Cn1:
            print(u"  铺法 #%d: 滑出 AD_%d!" % (ti, n + 1))
            ok = False
            continue
        holes = Cn1 - set(cells)
        sols = exact_cover_2x2(holes)
        good = [s for s in sols if len(s) == n + 1]
        if len(good) != 1:
            print(u"  铺法 #%d: 孔洞划分数 = %d (应为 1)" % (ti, len(good)))
            ok = False
            continue
        imgs = images_of(moved, good[0])
        if len(imgs) != 2 ** (n + 1):
            print(u"  铺法 #%d: 像数 = %d" % (ti, len(imgs)))
            ok = False
        all_imgs.extend(imgs)
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    print(u"  每铺法合法: %s | 像总数=%d 去重=%d | 全局双射: %s" %
          (ok, len(all_imgs), len(uniq), bijective))
    return ok and bijective


def main():
    results = []
    for n in (1, 2, 3):
        results.append(verify(n))
    print(u"总结: " + ", ".join("n=%d %s" % (n, "PASS" if r else "FAIL")
                                for n, r in zip((1, 2, 3), results)))
    if all(results):
        print(u"规则在 n=1,2,3 全部验证通过: 每铺法唯一合法滑动 + 全局双射.")


if __name__ == "__main__":
    main()
