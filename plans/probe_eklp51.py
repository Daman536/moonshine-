# -*- coding: utf-8 -*-
r"""
probe_eklp51: 用全局双射约束消解 n=2 卡死对的 8 种合法组合.

已知 (probe_eklp50): n=2 时 6 个铺法有唯一合法组合 (=swap 移动),
2 个铺法各有 8 个合法组合 (d=0, m=3). 双射要求 8 铺法的像集
两两不交且并集 = T(3) (64 个). 枚举 8×8 组合选择, 找出所有可行指派.

输出: 可行指派数 + 每个指派中 2 个问题铺法所选的组合 + 对应孔洞块位置,
据此推断确定性规则 (如 δ = f(块位置)).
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


def swap_mv(d, n):
    blk = None
    wht = None
    for c in d:
        if (c[0] + c[1] + n) % 2 == 0:
            blk = c
        else:
            wht = c
    return (wht[1] - blk[1], wht[0] - blk[0])


def valid_combos(t, n, Cn1):
    """所有 d=0 且 孔洞=恰(n+1)个不交2x2块 的 per-domino 9-move 组合."""
    doms = sorted(t, key=sorted)
    valid = []
    for combo in itertools.product(
            [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)], repeat=len(doms)):
        cells = []
        for d, mv in zip(doms, combo):
            for (a, b) in d:
                cells.append((a + mv[0], b + mv[1]))
        if len(cells) != len(set(cells)) or not set(cells) <= Cn1:
            continue
        holes = Cn1 - set(cells)
        sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
        if len(sols) == 1:
            valid.append((combo, sols[0]))
    return doms, valid


def images_of(combo, doms, blocks):
    """给定组合与孔洞块, 返回 2^(n+1) 个完整像 (含 2x2 填充)."""
    opts = []
    for blk in sorted(blocks, key=sorted):
        (i, j) = min(blk)
        opts.append([[frozenset(((i, j), (i + 1, j))),
                      frozenset(((i, j + 1), (i + 1, j + 1)))],
                     [frozenset(((i, j), (i, j + 1))),
                      frozenset(((i + 1, j), (i + 1, j + 1)))]])
    base = frozenset(move_domino(d, mv) for d, mv in zip(doms, combo))
    outs = []
    for fills in itertools.product(*opts):
        outs.append(base | frozenset(itertools.chain(*fills)))
    return outs


def main():
    n = 2
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    info = []
    for t in Tn:
        doms, valid = valid_combos(t, n, Cn1)
        info.append((t, doms, valid))
        print(u"铺法 %s: 组合数=%d" % ([sorted(d) for d in doms], len(valid)))

    # 找问题铺法 (组合数 > 1)
    amb = [(k, t, doms, valid) for k, (t, doms, valid) in enumerate(info) if len(valid) > 1]
    print(u"\n歧义铺法数 = %d" % len(amb))

    # 全局搜索: 每铺法选一个组合, 像集两两不交并覆盖 Tn1
    # 剪枝: 先收集每铺法每组合同的所有像
    def all_images(t_idx, combo_idx):
        t, doms, valid = info[t_idx]
        combo, blocks = valid[combo_idx]
        return images_of(combo, doms, blocks)

    # 歧义铺法的候选
    choices = []
    for (k, t, doms, valid) in amb:
        choices.append(list(range(len(valid))))

    sols_found = []
    for pick in itertools.product(*choices):
        imgs = []
        ok = True
        for (ai, (k, t, doms, valid)) in enumerate(amb):
            s = set(all_images(k, pick[ai]))
            if any(s & prev for prev in imgs):
                ok = False
                break
            imgs.append(s)
        if not ok:
            continue
        # 检查歧义铺法像与非歧义铺法像不交 (非歧义铺法像集合先算)
        fixed_imgs = []
        for (t, doms, valid) in info:
            if len(valid) == 1:
                fixed_imgs.extend(images_of(valid[0][0], doms, valid[0][1]))
        fixed_set = set(fixed_imgs)
        if any(s & fixed_set for s in imgs):
            continue
        union = set().union(*imgs) | fixed_set
        if union == Tn1 and sum(len(s) for s in imgs) + len(fixed_set) == len(Tn1):
            sols_found.append(pick)

    print(u"全局可行指派数 = %d" % len(sols_found))
    for pick in sols_found[:10]:
        print(u"  pick=%s" % (pick,))
        for ai, ci in enumerate(pick):
            k, t, doms, valid = amb[ai]
            combo, blocks = valid[ci]
            print(u"    铺法[%d] %s -> 组合 %s, 孔洞块 %s" % (
                k, [sorted(d) for d in doms], combo,
                [sorted(b) for b in sorted(blocks, key=sorted)]))
    if len(sols_found) == 0:
        print(u"\n无可行指派! 需放宽 (某些非歧义铺法也有多解?)")
        for (k, t, doms, valid) in info:
            if len(valid) != 1:
                print(u"  铺法[%d] 组合数=%d" % (k, len(valid)))


if __name__ == "__main__":
    main()
