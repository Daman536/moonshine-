# -*- coding: utf-8 -*-
"""
probe_eklp25: EKLP 滑动规则最终版 — 关键修正: 棋盘染色依赖 n!

规则:
  黑格 = (i+j+n) 为偶的格 (注意: 染色随 n 翻转!), 白格为 domino 另一格.
  滑动向量 mv = swap(w - b):
    白在黑东 (w-b=(1,0))  -> 北 (0,1)
    白在黑北 (w-b=(0,1))  -> 东 (1,0)
    白在黑西 (w-b=(-1,0)) -> 南 (0,-1)
    白在黑南 (w-b=(0,-1)) -> 西 (-1,0)

验证 (n=1..4): 对 T_n 每个铺法:
  1) 按规则滑动; 2) 无重叠且都在 AD_{n+1};
  3) 孔洞唯一划分成 n+1 个 2x2 块; 4) 每块 2 种填法 -> 2^(n+1) 像;
  5) 全部像两两不同且恰为 T_{n+1} (全局双射).

背景: probe_eklp24 用 (i+j) 偶做黑, n=2 通过但 n=1/3 全挂;
      n=1 唯一可行映射需要反向 -> 染色必须随 n 翻转 -> (i+j+n).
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


def slide_domino(d, n):
    """d: frozenset of 2 cells in AD(n). Returns moved domino (EKLP rule)."""
    a, b = sorted(d)
    # 黑格: (i+j+n) 偶
    if (a[0] + a[1] + n) % 2 == 0:
        blk, wht = a, b
    else:
        blk, wht = b, a
    dx, dy = wht[0] - blk[0], wht[1] - blk[1]
    mv = (dy, dx)  # swap
    return frozenset(((blk[0] + mv[0], blk[1] + mv[1]),
                      (wht[0] + mv[0], wht[1] + mv[1])))


def images_of(kept, blocks):
    """kept: list of moved dominoes; blocks: frozenset of 4-cell 2x2 blocks."""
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
    expect = 2 ** (n + 1) * len(Tn)
    print(u"=== n=%d -> %d: |T_%d|=%d, 期望像 %d, |T_%d|=%d" %
          (n, n + 1, n, len(Tn), expect, n + 1, len(Tn1)))
    all_imgs = []
    ok = True
    for ti, t in enumerate(Tn):
        moved = [slide_domino(d, n) for d in t]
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
        all_imgs.extend(imgs)
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    print(u"  每铺法合法: %s | 像总数=%d 去重=%d | 全局双射: %s" %
          (ok, len(all_imgs), len(uniq), bijective))
    return ok and bijective


def main():
    results = []
    for n in (1, 2, 3, 4):
        results.append(verify(n))
    print(u"总结: " + ", ".join("n=%d %s" % (n, "PASS" if r else "FAIL")
                                for n, r in zip((1, 2, 3, 4), results)))
    if all(results):
        print(u"EKLP 规则验证通过 (n=1..4): 黑格=(i+j+n)偶, mv=swap(w-b), "
              u"滑动后孔洞恰为 n+1 个 2x2 块, 每块 2 填法, 全局双射.")


if __name__ == "__main__":
    main()
