# -*- coding: utf-8 -*-
r"""
probe_eklp42: EKLP 经典规则的正解 — 钻石坐标系下的滑动.

关键认识: EKLP 的滑动发生在"钻石坐标系"(格子旋转 45 度).
在钻石坐标系中"滑动一步"对应正方形坐标系中的对角移动 (±1,±1).
滑动方向由 domino 的黑白箭头决定: 箭头(黑->白)在正方形坐标系有 4 个基数方向,
在钻石坐标系对应 4 个对角方向.

系统枚举: 
  黑格定义 2 种: (i+j+n) 偶 / (i+j+n+1) 偶 (相位)
  箭头方向->对角方向的映射: 4! = 24 种双射
共 48 条规则, 全部在 n=1..4 上验证 (像无碰撞+在 AD(n+1) 内+孔洞=n+1 个 2x2 块+全局双射).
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


DIAGS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]
CARDS = [(1, 0), (-1, 0), (0, 1), (0, -1)]


def rule_move(d, n, phase, perm):
    """phase 0/1: 黑格 = (i+j+n+phase) 偶. perm: card_index -> diag_index."""
    a, b = sorted(d)
    if (a[0] + a[1] + n + phase) % 2 == 0:
        blk, wht = a, b
    else:
        blk, wht = b, a
    v = (wht[0] - blk[0], wht[1] - blk[1])
    ci = CARDS.index(v)
    return DIAGS[perm[ci]]


def slide_and_check(t, n, Cn1, phase, perm):
    moved = [move_domino(d, rule_move(d, n, phase, perm)) for d in t]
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


def verify(n, phase, perm):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    n_legal = 0
    n_holes_ok = 0
    for t in Tn:
        ok, hok, imgs = slide_and_check(t, n, Cn1, phase, perm)
        if ok:
            n_legal += 1
        if hok:
            n_holes_ok += 1
            all_imgs.extend(imgs)
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    return len(Tn), n_legal, n_holes_ok, len(all_imgs), len(uniq), len(Tn1), bijective


def perm_name(perm):
    # arrow E,W,N,S -> diag name
    names = ["NE", "NW", "SE", "SW"]
    ci_names = ["E", "W", "N", "S"]
    return u",".join(u"%s->%s" % (ci_names[i], names[perm[i]]) for i in range(4))


def main():
    winners = []
    for phase in (0, 1):
        for perm in itertools.permutations(range(4)):
            res = []
            for n in (1, 2, 3, 4):
                res.append(verify(n, phase, perm))
            all_pass = all(r[6] for r in res)
            tag = u"phase=%d [%s]" % (phase, perm_name(perm))
            if all_pass:
                winners.append(tag)
                print(u"PASS 全部: %s" % tag)
            else:
                brief = u"; ".join(u"n=%d 合法%d/像%d/双射%s" % (i + 1, r[1], r[3], r[6])
                                   for i, r in enumerate(res))
                print(u"fail: %s | %s" % (tag, brief))
    print()
    print(u"=== 通过 n=1..4 的规则 ===")
    for w in winners:
        print(w)


if __name__ == "__main__":
    main()
