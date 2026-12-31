# -*- coding: utf-8 -*-
"""
probe_eklp23: 只用 4 个 cardinal 动作, 检验 n=2 -> n=3 是否已经是全局双射.

背景 (probe_eklp22 + dbg_eklp21):
  - 9 动作框架下, 8 个铺法中 6 个被唯一强制, 且其唯一组合全部只用 cardinal 动作;
  - #2/#5 各有 8 个组合, 其中 4 个含对角动作, 与强制像拼起来恰有 4 组双射解
    (彼此相差中心 2x2 的对角方向) -> 9 动作框架有冗余自由度;
  - 真正的 EKLP shuffle 应只用 cardinal 动作. 假设: cardinal-only 下每个铺法
    恰有唯一合法组合, 且 8 个像集恰好划分 T_3 (64 个两两不同).

步骤:
  1) MOVES = 4 个 cardinal; 枚举每个铺法的合法组合 (孔洞须唯一 2x2 划分, n+1 块);
  2) 打印每个铺法的组合数与动作表;
  3) 汇总所有像, 检验 64 个像两两不同且恰为 T_3;
  4) 若成立, 打印完整规则表 (每个铺法的 (domino -> 方向)) 供推导封闭规则.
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


MOVES = ((1, 0), (-1, 0), (0, 1), (0, -1))


def valid_combos(n, t):
    Cn1 = set(cells2(n + 1))
    doms = sorted(t, key=sorted)
    out = []

    def rec(idx, covered, acts):
        if idx == len(doms):
            holes = Cn1 - covered
            sols = exact_cover_2x2(holes)
            good = [s for s in sols if len(s) == n + 1]
            if len(good) == 1:
                out.append((dict(acts), good[0]))
            return
        d = doms[idx]
        a, b = sorted(d)
        for mv in MOVES:
            na = (a[0] + mv[0], a[1] + mv[1])
            nb = (b[0] + mv[0], b[1] + mv[1])
            if na not in Cn1 or nb not in Cn1:
                continue
            nd = frozenset((na, nb))
            if nd & covered:
                continue
            acts[d] = mv
            rec(idx + 1, covered | set(nd), acts)
            del acts[d]

    rec(0, set(), {})
    return out


def images_of(kept, blocks):
    """kept: list of domino-frozensets; blocks: frozenset of 4-cell blocks.
    Each block gets BOTH its dominoes (2 ways to tile a 2x2)."""
    opts = []
    for blk in sorted(blocks, key=sorted):
        (i, j) = min(blk)
        opts.append([[frozenset(((i, j), (i + 1, j))),
                      frozenset(((i, j + 1), (i + 1, j + 1)))],
                     [frozenset(((i, j), (i, j + 1))),
                      frozenset(((i + 1, j), (i + 1, j + 1)))]])
    outs = []
    for combo in itertools.product(*opts):
        tiling = frozenset(kept) | frozenset(itertools.chain(*combo))
        outs.append(tiling)
    return outs


def main():
    n = 2
    T3 = set(all_tilings(3))
    T2 = all_tilings(2)
    print("|T3| =", len(T3))
    all_imgs = []
    ok = True
    for ti, t in enumerate(T2):
        cs = valid_combos(n, t)
        print(u"铺法 #%d: %d 个组合" % (ti, len(cs)))
        if len(cs) != 1:
            ok = False
            for k, (acts, blocks) in enumerate(cs):
                print(u"  combo%d: %s" % (k,
                      {tuple(sorted(d)): mv for d, mv in sorted(acts.items(), key=lambda kv: sorted(kv[0]))}))
            continue
        acts, blocks = cs[0]
        print(u"  动作: %s" % {tuple(sorted(d)): mv
                               for d, mv in sorted(acts.items(), key=lambda kv: sorted(kv[0]))})
        print(u"  孔块: %s" % [tuple(sorted(b)) for b in sorted(blocks, key=sorted)])
        kept = []
        for d in sorted(t, key=sorted):
            a, b = sorted(d)
            mv = acts[d]
            kept.append(frozenset(((a[0] + mv[0], a[1] + mv[1]),
                                   (b[0] + mv[0], b[1] + mv[1]))))
        imgs = images_of(kept, blocks)
        print(u"  像 %d 个" % len(imgs))
        all_imgs.extend(imgs)
    print("cardinal-only 每铺法唯一组合:", ok)
    uniq = set(all_imgs)
    print("像总数 = %d, 去重 = %d, |T3| = %d" % (len(all_imgs), len(uniq), len(T3)))
    print("全局双射:", uniq == T3 and len(all_imgs) == len(T3))
    dup = [im for im in uniq if all_imgs.count(im) > 1]
    if dup:
        print("重复像示例数:", len(dup))


if __name__ == "__main__":
    main()
