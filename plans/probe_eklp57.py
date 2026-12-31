# -*- coding: utf-8 -*-
r"""
probe_eklp57: n=3 全量回溯自由搜索 — 每 domino 9 种单位移动, 剪枝: 碰撞.

目标: 收集每个 T(3) 铺法的 所有 合法组合 (像无碰撞 ⊆ AD(4), 孔洞 = 恰 4 个
不交 2x2 块且唯一覆盖). 然后聚合: 每 domino 位置类在各铺法的选项,
判断是否存在确定性规则 (同位置类 -> 同移动), 并与 swap 规则对比.

n=2 先跑一遍验证搜索器 (应复现 probe_eklp50: 6 铺法唯一组合=swap, 2 铺法 8 组合).
"""
import itertools
import sys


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


def swap_mv(d, n):
    blk = None
    wht = None
    for c in d:
        if (c[0] + c[1] + n) % 2 == 0:
            blk = c
        else:
            wht = c
    return (wht[1] - blk[1], wht[0] - blk[0])


MOVES9 = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]


def search_tiling(t, n, Cn1):
    """回溯搜索所有合法组合. 返回 (doms排序, [(combo, blocks), ...])."""
    doms = sorted(t, key=sorted)
    k = len(doms)
    # 每 domino 预计算 9 个像 (全部在 AD(n+1) 内, 单位移动必在)
    imgs = []
    for d in doms:
        lst = []
        for mv in MOVES9:
            img = frozenset(((a[0] + mv[0], a[1] + mv[1]) for a in d))
            lst.append((mv, img))
        imgs.append(lst)
    # domino 排序: 按 min cell (确定性)
    valid = []
    used = [False] * k

    def rec(idx, occupied, combo):
        if idx == k:
            holes = Cn1 - occupied
            sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
            if len(sols) == 1:
                valid.append((tuple(combo), sols[0]))
            return
        # 剩余 domino 还需 2*(k-idx) 格; 可行性剪枝(弱)
        for mv, img in imgs[idx]:
            if img & occupied:
                continue
            rec(idx + 1, occupied | img, combo + [mv])

    rec(0, frozenset(), [])
    return doms, valid


def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    Tn = all_tilings(n)
    Cn1 = set(cells2(n + 1))
    print(u"=== n=%d 全量回溯自由搜索 (9 moves/domino) ===" % n)
    n_forced_swap = 0
    n_multi = 0
    n_none = 0
    for t in Tn:
        doms, valid = search_tiling(t, n, Cn1)
        swap_combo = tuple(swap_mv(d, n) for d in doms)
        has_swap = any(c == swap_combo for c, _ in valid)
        if len(valid) == 0:
            n_none += 1
            print(u"铺法 %s: 无合法组合!!" % [sorted(d) for d in doms])
        elif len(valid) == 1:
            if has_swap:
                n_forced_swap += 1
            else:
                print(u"铺法 %s: 唯一组合但非swap: %s" % (
                    [sorted(d) for d in doms], valid[0][0]))
        else:
            n_multi += 1
        if len(valid) != 1 or not has_swap:
            print(u"铺法 %s: 组合数=%d swap在列=%s" % (
                [sorted(d) for d in doms], len(valid), has_swap))
            if len(valid) <= 12:
                for combo, blocks in valid:
                    print(u"   combo=%s blocks=%s" % (
                        combo, [sorted(b) for b in sorted(blocks, key=sorted)]))
            else:
                # 只打印每 domino 选项集
                for kk, d in enumerate(doms):
                    opts = sorted(set(v[0][kk] for v in valid))
                    print(u"   domino %s: 选项 %s" % (sorted(d), opts))
    print(u"统计: 唯一且=swap: %d, 多组合: %d, 无组合: %d (总 %d)" % (
        n_forced_swap, n_multi, n_none, len(Tn)))


if __name__ == "__main__":
    main()
