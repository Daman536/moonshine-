# -*- coding: utf-8 -*-
r"""
probe_eklp44: EKLP 破坏规则验证 (关键: 相位用内层阶 n=m-1).

规则 (AD(m) -> AD(m-1)):
  对 T' 的每个 domino D':
    H 型 D'={(a,b),(a+1,b)}: 若 (a+b+n) 偶 -> 候选 = D'-(0,1); 否则候选 = D'+(0,1)
      (n = m-1; 依据: 候选 D 的 mv=swap(D), black=(i+j+n) 偶)
    V 型 D'={(a,b),(a,b+1)}: 若 (a+b+n) 偶 -> 候选 = D'-(1,0); 否则候选 = D'+(1,0)
    (注意 H 的两个分支是 D'-(0,±1), V 的是 D'-(±1,0))
  kept = 候选 ⊂ AD(n) 的 domino (滑回候选位置);
  filler = 其余 (应恰好构成 m 个不交 2x2 块, 每块被 2 个平行 domino 覆盖).

验证: 对 m=2,3,4 的所有铺法:
  (a) filler 数 = 2m;
  (b) filler 格集 = m 个不交 2x2 块, 每块恰被 2 个平行 domino 覆盖;
  (c) kept 滑回后恰好铺满 AD(m-1) (无碰撞全覆盖).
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


def candidate_preimage(d, n):
    """d 在 AD(n+1) 中, n = 内层阶. 返回候选 preimage (不检查是否在 AD(n))."""
    a, b = sorted(d)
    if a[1] == b[1]:  # H
        if (a[0] + a[1] + n) % 2 == 0:
            return frozenset(((a[0], a[1] - 1), (b[0], b[1] - 1)))
        else:
            return frozenset(((a[0], a[1] + 1), (b[0], b[1] + 1)))
    else:  # V
        if (a[0] + a[1] + n) % 2 == 0:
            return frozenset(((a[0] - 1, a[1]), (b[0] - 1, b[1])))
        else:
            return frozenset(((a[0] + 1, a[1]), (b[0] + 1, b[1])))


def destroy(t, m):
    """T' 铺 AD(m). 返回 (kept_cells 或 None, fillers, ok, reason)."""
    n = m - 1
    Cn = set(cells2(n))
    kept = []
    fillers = []
    for d in t:
        cand = candidate_preimage(d, n)
        if cand <= Cn:
            kept.append(cand)
        else:
            fillers.append(d)
    # (a) filler 数
    if len(fillers) != 2 * m:
        return None, fillers, False, u"filler数=%d≠%d" % (len(fillers), 2 * m)
    # (b) filler 格 = m 个不交 2x2 块, 每块 2 个平行 domino
    fcells = []
    for d in fillers:
        fcells.extend(d)
    if len(fcells) != len(set(fcells)):
        return None, fillers, False, u"filler 格重叠"
    fc = set(fcells)
    if len(fc) != 4 * m:
        return None, fillers, False, u"filler 格数=%d≠%d" % (len(fc), 4 * m)
    blocks = []
    rem = set(fc)
    while rem:
        c = min(rem)
        i, j = c
        blk = frozenset(((i, j), (i + 1, j), (i, j + 1), (i + 1, j + 1)))
        if not blk <= rem:
            return None, fillers, False, u"filler 格非 2x2 块结构 @ %s" % (c,)
        blocks.append(blk)
        rem -= blk
    # 每块被 2 个平行 domino 覆盖
    for blk in blocks:
        ds = [d for d in fillers if set(d) <= blk]
        if len(ds) != 2:
            return None, fillers, False, u"块 %s 被覆盖数=%d" % (tuple(sorted(blk)), len(ds))
        (d1, d2) = sorted(ds, key=sorted)
        a1, b1 = sorted(d1)
        a2, b2 = sorted(d2)
        ori1 = u"H" if a1[1] == b1[1] else u"V"
        ori2 = u"H" if a2[1] == b2[1] else u"V"
        if ori1 != ori2:
            return None, fillers, False, u"块 %s 两 domino 不平行" % (tuple(sorted(blk)),)
    # (c) kept 滑回铺满 AD(n)
    kcells = []
    for d in kept:
        kcells.extend(d)
    if len(kcells) != len(set(kcells)):
        return None, fillers, False, u"kept 滑回碰撞"
    if set(kcells) != Cn:
        miss = Cn - set(kcells)
        extra = set(kcells) - Cn
        return None, fillers, False, u"kept 覆盖差: 缺%s 多%s" % (sorted(miss), sorted(extra))
    return kept, fillers, True, u""


def main():
    for m in (2, 3, 4):
        T = all_tilings(m)
        n_ok = 0
        fails = []
        for ti, t in enumerate(T):
            kept, fillers, ok, reason = destroy(t, m)
            if ok:
                n_ok += 1
            else:
                fails.append((ti, reason, fillers))
        print(u"m=%d: 铺法=%d 破坏合法=%d 失败=%d" % (m, len(T), n_ok, len(fails)))
        for ti, reason, fillers in fails[:5]:
            print(u"  失败 #%d: %s" % (ti, reason))
            print(u"    fillers: %s" % [sorted(d) for d in sorted(fillers, key=sorted)])
        print()


if __name__ == "__main__":
    main()
