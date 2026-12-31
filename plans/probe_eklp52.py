# -*- coding: utf-8 -*-
r"""
probe_eklp52: 确定性对角移动规则穷举 (分阶段过滤 n=1 -> 2 -> 3 -> 4).

背景: probe_eklp43 只试了 rot^k(arrow) (基数方向), 从未试过 4 个对角方向!
本探针穷举 mv 表: key -> diag_move, diag_move ∈ {(1,1),(1,-1),(-1,1),(-1,-1)}.

key 族:
  A) 黑格 parity (i%2, j%2)            -> 4 keys, 4^4  = 256 表
  B) 黑格 quadrant (sgn(i+.5), sgn(j+.5)) -> 4 keys, 256 表
  C) (orientation, 黑格 parity)        -> 8 keys, 4^8  = 65536 表
  D) (orientation, 黑格 quadrant)      -> 8 keys, 65536 表
  E) 黑格 (i%2, j%2) 与白格 (i%2,j%2) 有序对 -> 12 keys (4^12 太多, 暂缓)

验证: 每 tiling -> 移动后像无碰撞且 ⊆ AD(n+1); 孔洞 = 恰 n+1 个不交 2x2 块
(唯一精确覆盖); 每块 2 种填充 -> 2^(n+1) 像; 全局 双射 (计数+集合相等).
分阶段: 先 n=1 过滤, 幸存者进 n=2, 再 n=3, n=4.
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


DIAGS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]


def bw(d, n):
    blk = None
    wht = None
    for c in d:
        if (c[0] + c[1] + n) % 2 == 0:
            blk = c
        else:
            wht = c
    return blk, wht


def make_keyfn(family):
    if family == "A":
        def kf(d, n):
            (i, j) = bw(d, n)[0]
            return (i % 2) * 2 + (j % 2)
        nk = 4
    elif family == "B":
        def kf(d, n):
            (i, j) = bw(d, n)[0]
            return (1 if i + 0.5 > 0 else 0) * 2 + (1 if j + 0.5 > 0 else 0)
        nk = 4
    elif family == "C":
        def kf(d, n):
            (p, q) = sorted(d)
            ori = 0 if p[1] == q[1] else 1
            (i, j) = bw(d, n)[0]
            return ori * 4 + (i % 2) * 2 + (j % 2)
        nk = 8
    elif family == "D":
        def kf(d, n):
            (p, q) = sorted(d)
            ori = 0 if p[1] == q[1] else 1
            (i, j) = bw(d, n)[0]
            return ori * 4 + (1 if i + 0.5 > 0 else 0) * 2 + (1 if j + 0.5 > 0 else 0)
        nk = 8
    return kf, nk


def verify(n, kf, table):
    """返回 (合法数, 孔洞对数, 像, 去重像) 或在首个失败处提前返回 None 加速."""
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    n_legal = 0
    n_holes_ok = 0
    for t in Tn:
        moved = []
        cells = []
        ok = True
        for d in t:
            mv = table[kf(d, n)]
            img = frozenset(((a[0] + mv[0], a[1] + mv[1]) for a in d))
            moved.append(img)
            cells.extend(img)
        if len(cells) != len(set(cells)) or not set(cells) <= Cn1:
            continue
        n_legal += 1
        holes = Cn1 - set(cells)
        sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
        if len(sols) != 1:
            continue
        n_holes_ok += 1
        blocks = sols[0]
        opts = []
        for blk in sorted(blocks, key=sorted):
            (i, j) = min(blk)
            opts.append([[frozenset(((i, j), (i + 1, j))),
                          frozenset(((i, j + 1), (i + 1, j + 1)))],
                         [frozenset(((i, j), (i, j + 1))),
                          frozenset(((i + 1, j), (i + 1, j + 1)))]])
        base = frozenset(moved)
        for fills in itertools.product(*opts):
            all_imgs.append(base | frozenset(itertools.chain(*fills)))
    if n_holes_ok != len(Tn):
        return False
    uniq = set(all_imgs)
    return len(all_imgs) == len(Tn1) and uniq == Tn1


def stage_filter(n, family, survivors):
    kf, nk = make_keyfn(family)
    out = []
    for tbl in survivors:
        if verify(n, kf, tbl):
            out.append(tbl)
    return out, nk


def main():
    for family in ("A", "B", "C", "D"):
        kf, nk = make_keyfn(family)
        print(u"=== 族 %s (%d keys, %d 表) ===" % (family, nk, 4 ** nk))
        cur = list(itertools.product(DIAGS, repeat=nk))
        for n in (1, 2, 3, 4):
            cur, _ = stage_filter(n, family, cur)
            print(u"  n=%d 幸存规则数 = %d" % (n, len(cur)))
            if not cur:
                break
        for tbl in cur[:6]:
            print(u"  幸存: %s" % (tbl,))
        print()


if __name__ == "__main__":
    main()
