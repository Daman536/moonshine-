# -*- coding: utf-8 -*-
"""
probe_eklp26: n=3 全量枚举合法动作组合, 提取强制样本, 检验 swap 规则的两个相位.

背景 (n=2 地面真值):
  - 规则候选: 黑格=(i+j)偶, mv=swap(w-b) (白在黑东->北, 白在黑北->东,
    白在黑西->南, 白在黑南->西); 36 个强制实例全部吻合;
  - 但含 "卡死对" (相邻平行 domino 形成 2x2 且两黑格在该 2x2 的同一条对角线上,
    即 swap 动作互相碰撞形成 2-循环) 的铺法 (#2/#5) 需要特殊处理:
    两 domino 一起沿对角线移动;
  - n=1 时双射要求相位翻转 (黑=(i+j)奇). 需 n=3 数据判定相位与卡死规则.

步骤:
  1) 枚举 T_3 (64 个铺法) 每个的合法组合数 (9 动作, 孔洞唯一划分 n+1=4 块);
  2) 打印组合数分布;
  3) 对唯一组合的铺法, 输出动作表并对照 swap 规则两个相位统计吻合数;
  4) 收集 (domino位置, 动作) 样本中与相位0/1规则矛盾的具体案例.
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


MOVES = ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1),
         (1, 1), (1, -1), (-1, 1), (-1, -1))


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


def swap_rule_move(d, phase):
    """phase=0: 黑=(i+j)偶; phase=1: 黑=(i+j)奇. mv=swap(w-b)."""
    a, b = sorted(d)
    if (a[0] + a[1] + phase) % 2 == 0:
        blk, wht = a, b
    else:
        blk, wht = b, a
    return (wht[1] - blk[1], wht[0] - blk[0])


def main():
    n = 3
    T3 = all_tilings(n)
    print(u"|T_3| =", len(T3))
    sys.stdout.flush()
    dist = {}
    forced_acts = {}   # tiling index -> acts dict
    for ti, t in enumerate(T3):
        cs = valid_combos(n, t)
        k = len(cs)
        dist[k] = dist.get(k, 0) + 1
        if k == 1:
            forced_acts[ti] = cs[0][0]
        if ti % 8 == 0:
            print(u"...处理到铺法 #%d (当前组合数 %d)" % (ti, k))
            sys.stdout.flush()
    print(u"组合数分布:", sorted(dist.items()))
    print(u"唯一组合铺法数:", len(forced_acts))
    # 相位检验
    for phase in (0, 1):
        match = 0
        mism = []
        total = 0
        for ti, acts in forced_acts.items():
            for d, mv in acts.items():
                total += 1
                if swap_rule_move(d, phase) == mv:
                    match += 1
                else:
                    mism.append((ti, tuple(sorted(d)), mv))
        print(u"相位 %d: 强制样本 %d, 吻合 %d, 矛盾 %d" % (phase, total, match, len(mism)))
        if mism:
            print(u"  相位 %d 矛盾样例(前10):" % phase)
            for ti, d, mv in mism[:10]:
                print(u"   铺法#%d %s -> %s (规则给 %s)" %
                      (ti, d, mv, swap_rule_move(frozenset(d), phase)))
    # 保存强制动作表到文件供后续分析
    with open("eklp26_forced.txt", "w", encoding="utf-8") as f:
        for ti in sorted(forced_acts):
            acts = forced_acts[ti]
            f.write("TILING %d\n" % ti)
            for d in sorted(acts, key=sorted):
                f.write("  %s -> %s\n" % (tuple(sorted(d)), acts[d]))
    print(u"强制动作表已写入 eklp26_forced.txt")


if __name__ == "__main__":
    main()
