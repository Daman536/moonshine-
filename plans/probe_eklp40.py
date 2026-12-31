# -*- coding: utf-8 -*-
r"""
probe_eklp40: 四种刚性平移规则系统对比 (无卡死对概念).

规则 (黑格 = (i+j+n) 偶):
  R1: mv = 单位向量(w-b)   — 从黑格直接滑向白格方向 (白东->东, 白北->北)
  R2: mv = 单位向量(b-w)   — 反向
  R3: mv = rot90CCW(w-b)   — 之前验证的 swap 规则 (有 2-cycle 卡死对)
  R4: mv = rot90CW(w-b)

对每个规则每个 n=1..4 检查:
  合法铺法数 (像无碰撞且在 AD(n+1) 内), 孔洞是否恰好 n+1 个不交 2x2 块,
  像总数, 去重数, 期望 |T_{n+1}|, 是否双射.
R1/R2 数学上不存在 2-cycle (2-cycle 会强制 mv = -mv), 若通过则机制封闭.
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


def rule_move(d, n, rule):
    a, b = sorted(d)
    if (a[0] + a[1] + n) % 2 == 0:
        blk, wht = a, b
    else:
        blk, wht = b, a
    dx = wht[0] - blk[0]
    dy = wht[1] - blk[1]
    if rule == "R1":
        return (dx, dy)
    if rule == "R2":
        return (-dx, -dy)
    if rule == "R3":
        return (dy, dx)
    if rule == "R4":
        return (-dy, -dx)
    raise ValueError(rule)


def slide_and_check(t, n, Cn1, rule):
    """返回 (ok, holes_ok, imgs). imgs 为 None 若孔洞结构不对."""
    moved = [move_domino(d, rule_move(d, n, rule)) for d in t]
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


def verify(n, rule):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    n_legal = 0
    n_holes_ok = 0
    for t in Tn:
        ok, hok, imgs = slide_and_check(t, n, Cn1, rule)
        if ok:
            n_legal += 1
        if hok:
            n_holes_ok += 1
            all_imgs.extend(imgs)
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    return len(Tn), n_legal, n_holes_ok, len(all_imgs), len(uniq), len(Tn1), bijective


def main():
    for rule in ("R1", "R2", "R3", "R4"):
        print(u"=== 规则 %s ===" % rule)
        for n in (1, 2, 3, 4):
            nt, nl, nh, ni, nu, ne, bij = verify(n, rule)
            print(u"n=%d: 铺法=%d 合法=%d 孔洞对=%d 像=%d 去重=%d 期望=%d 双射=%s" % (
                n, nt, nl, nh, ni, nu, ne, bij))
        print()


if __name__ == "__main__":
    main()
