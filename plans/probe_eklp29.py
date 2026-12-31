# -*- coding: utf-8 -*-
"""
probe_eklp29: 半格独立移动模型 — 穷举约定, 推导真正的 EKLP 机制.

模型: 每个 domino 拆成两个半格 (黑半格 b, 白半格 w). 约定是一个函数:
  垂直 domino -> (黑半格方向 db_v, 白半格方向 dw_v)
  水平 domino -> (黑半格方向 db_h, 白半格方向 dw_h)
每个半格独立移动 1 步. 穷举 4^4 * 2(相位) = 512 个约定.

判定 (对每个铺法):
  1) 移动后的半格头全部落在 AD_{n+1} 且两两不同 (碰撞自动被后面排除);
  2) 孔洞 = AD_{n+1} \ 头集合, 恰有唯一划分成 n+1 个 2x2 块;
  3) 头集合区域有唯一完美匹配 (即新 domino 的配对被强制);
  4) 像数 = 2^(n+1) (每块 2 填法);
全局判定: 所有像两两不同且恰为 T_{n+1}.

先在 n=1 筛选, 幸存者再测 n=2, 再测 n=3.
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


def matchings_count(cells_set):
    """头集合区域的完美匹配数 (domino tiling count)."""
    cs = frozenset(cells_set)
    cnt = [0]

    def rec(rem):
        if not rem:
            cnt[0] += 1
            if cnt[0] > 1:
                raise RuntimeError
            return
        a = min(rem)
        for di, dj in ((1, 0), (0, 1)):
            b = (a[0] + di, a[1] + dj)
            if b in rem:
                rec(rem - {a, b})

    try:
        rec(cs)
    except RuntimeError:
        return 2
    return cnt[0]


DIRS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def apply_convention(t, phase, conv):
    """conv = (db_v, dw_v, db_h, dw_h). 返回头集合 list 或 None (出界)."""
    db_v, dw_v, db_h, dw_h = conv
    heads = []
    for d in t:
        a, b = sorted(d)
        if (a[0] + a[1] + phase) % 2 == 0:
            blk, wht = a, b
        else:
            blk, wht = b, a
        if blk[0] == wht[0]:  # vertical
            db, dw = db_v, dw_v
        else:
            db, dw = db_h, dw_h
        heads.append((blk[0] + db[0], blk[1] + db[1]))
        heads.append((wht[0] + dw[0], wht[1] + dw[1]))
    return heads


def test_convention(n, phase, conv, Tn, Tn1, Cn1):
    """返回 (ok, images). ok=False 表示该约定在规模 n 失败."""
    images = []
    for t in Tn:
        heads = apply_convention(t, phase, conv)
        if len(heads) != len(set(heads)):
            return False, None
        if not set(heads) <= Cn1:
            return False, None
        holes = set(Cn1) - set(heads)
        sols = exact_cover_2x2(holes)
        good = [s for s in sols if len(s) == n + 1]
        if len(good) != 1:
            return False, None
        if matchings_count(heads) != 1:
            return False, None
        # 头区域唯一匹配: 求出该匹配
        hs = set(heads)
        pairing = []

        def rec(rem):
            if not rem:
                return True
            a = min(rem)
            for di, dj in ((1, 0), (0, 1)):
                b = (a[0] + di, a[1] + dj)
                if b in rem:
                    pairing.append(frozenset((a, b)))
                    if rec(rem - {a, b}):
                        return True
                    pairing.pop()
            return False

        rec(hs)
        # 每块 2 填法
        opts = []
        for blk in sorted(good[0], key=sorted):
            (i, j) = min(blk)
            opts.append([[frozenset(((i, j), (i + 1, j))),
                          frozenset(((i, j + 1), (i + 1, j + 1)))],
                         [frozenset(((i, j), (i, j + 1))),
                          frozenset(((i + 1, j), (i + 1, j + 1)))]])
        for combo in itertools.product(*opts):
            images.append(frozenset(pairing) | frozenset(itertools.chain(*combo)))
    return True, images


def main():
    T1 = all_tilings(1)
    T2s = set(all_tilings(2))
    T2 = all_tilings(2)
    T3s = set(all_tilings(3))
    T3 = all_tilings(3)
    C2 = set(cells2(2))
    C3 = set(cells2(3))
    C4 = set(cells2(4))
    T4s = set(all_tilings(4))

    print(u"阶段1: n=1 筛选 512 个约定...")
    survivors1 = []
    for phase in (0, 1):
        for conv in itertools.product(DIRS, repeat=4):
            ok, imgs = test_convention(1, phase, conv, T1, T2s, C2)
            if ok and len(imgs) == 8 and set(imgs) == T2s and len(set(imgs)) == 8:
                survivors1.append((phase, conv))
    print(u"n=1 幸存约定数:", len(survivors1))

    print(u"阶段2: n=2 测试幸存者...")
    survivors2 = []
    for phase, conv in survivors1:
        ok, imgs = test_convention(2, phase, conv, T2, T3s, C3)
        if ok and len(imgs) == 64 and set(imgs) == T3s and len(set(imgs)) == 64:
            survivors2.append((phase, conv))
    print(u"n=2 幸存约定数:", len(survivors2))
    for phase, conv in survivors2:
        print(u"  phase=%d conv=%s" % (phase, conv))

    print(u"阶段3: n=3 验证幸存者...")
    final = []
    for phase, conv in survivors2:
        ok, imgs = test_convention(3, phase, conv, T3, T4s, C4)
        good = ok and len(imgs) == 1024 and set(imgs) == T4s and len(set(imgs)) == 1024
        print(u"  phase=%d conv=%s -> %s" % (phase, conv, "PASS" if good else "FAIL"))
        if good:
            final.append((phase, conv))
    print(u"最终幸存约定:", final)


if __name__ == "__main__":
    main()
