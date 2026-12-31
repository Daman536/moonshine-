# -*- coding: utf-8 -*-
r"""
probe_eklp48: n=4 无望铺法深度诊断.

背景: swap 规则 + 卡死对对角修正 在 n=1,2,3 双射, n=4 有 4 个铺法
无论卡死对怎么动都无法修复 (probe_eklp39/45). 本探针:
1. 对所有 T(4) 铺法计算 base swap 像, 分类:
   A) 像有碰撞/越界;  B) 像无碰撞但孔洞不是 5 个不交 2x2 块;  C) 通过.
2. 对 B 类铺法: 找出冲突 domino (像与其他像共享格子的), 打印 base swap 孔洞结构.
3. 对 B 类铺法: 自由搜索 — 冲突 domino 各自可取 9 种刚性移动 (9^k 组合),
   其余 domino 保持 swap. 找出使孔洞 = 5 个不交 2x2 块的组合.
4. 聚合成功组合中每个 domino 的偏差 (从 swap 到什么移动), 推断规则修正模式.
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
    """black = (i+j+n) even; mv = (wht[1]-blk[1], wht[0]-blk[0])."""
    blk = None
    wht = None
    for c in d:
        if (c[0] + c[1] + n) % 2 == 0:
            blk = c
        else:
            wht = c
    return (wht[1] - blk[1], wht[0] - blk[0])


MOVES9 = [(dx, dy) for dx in (-1, 0, 1) for dy in (-1, 0, 1)]


def check_images(images, Cn1, n):
    """返回 (legal, holes_ok, blocks). legal=无碰撞且⊆AD(n+1); holes_ok=孔洞=恰n+1个2x2块."""
    cells = []
    for d in images:
        cells.extend(d)
    if len(cells) != len(set(cells)) or not set(cells) <= Cn1:
        return False, False, None
    holes = Cn1 - set(cells)
    sols = [s for s in exact_cover_2x2(holes) if len(s) == n + 1]
    if len(sols) != 1:
        return True, False, None
    return True, True, sols[0]


def main():
    n = 4
    Tn = all_tilings(n)
    Cn1 = set(cells2(n + 1))
    print(u"n=%d 铺法数=%d" % (n, len(Tn)))

    catA = []   # 像碰撞/越界
    catB = []   # 像合法但孔洞结构错误
    ok = 0
    for t in Tn:
        images = [move_domino(d, swap_mv(d, n)) for d in t]
        legal, hok, blocks = check_images(images, Cn1, n)
        if not legal:
            catA.append((t, images))
        elif not hok:
            catB.append((t, images))
        else:
            ok += 1
    print(u"通过=%d  A类(碰撞/越界)=%d  B类(孔洞结构错)=%d" % (ok, len(catA), len(catB)))

    # 冲突 domino 判定: 像与其他像共享格子的 domino
    def conflict_idx(images):
        conf = set()
        for i in range(len(images)):
            for j in range(len(images)):
                if i != j and (images[i] & images[j]):
                    conf.add(i)
                    conf.add(j)
        return sorted(conf)

    print()
    print(u"=== A类详情 (前 5 个) ===")
    for t, images in catA[:5]:
        conf = conflict_idx(images)
        print(u"铺法 %s" % [sorted(d) for d in sorted(t, key=sorted)])
        print(u"  冲突 domino 索引 %s: %s" % (conf, [sorted(images[i]) for i in conf]))
        # 冲突详情
        for i in conf:
            others = [(j, sorted(images[i] & images[j])) for j in range(len(images))
                      if j != i and (images[i] & images[j])]
            print(u"    domino %s swap像 %s 与 %s 冲突" % (
                sorted(sorted(t, key=sorted)[i]), sorted(images[i]), others))
        print()

    print()
    print(u"=== B类详情 ===")
    print(u"B类数量=%d" % len(catB))
    for t, images in catB[:6]:
        conf = conflict_idx(images)
        cells = []
        for d in images:
            cells.extend(d)
        holes = Cn1 - set(cells)
        print(u"铺法 %s" % [sorted(d) for d in sorted(t, key=sorted)])
        print(u"  冲突 domino: %s" % [(i, sorted(images[i])) for i in conf])
        print(u"  孔洞(%d格): %s" % (len(holes), sorted(holes)))
        print()

    # 自由搜索: B类铺法, 冲突 domino 各取 9 移动, 其余 swap
    print(u"=== B类自由搜索 (冲突 domino 9^k 组合) ===")
    dev_stats = {}
    n_solved = 0
    for t, images in catB:
        doms = sorted(t, key=sorted)
        conf = conflict_idx(images)
        k = len(conf)
        found = []
        for combo in itertools.product(MOVES9, repeat=k):
            new_images = list(images)
            for pos, idx in enumerate(conf):
                new_images[idx] = move_domino(doms[idx], combo[pos])
            legal, hok, blocks = check_images(new_images, Cn1, n)
            if legal and hok:
                found.append((combo, blocks))
        if found:
            n_solved += 1
        print(u"铺法 %s: 冲突k=%d 成功组合=%d" % (
            [sorted(d) for d in doms], k, len(found)))
        for combo, blocks in found[:4]:
            devs = [(i, sorted(doms[i]), swap_mv(doms[i], n), combo[p])
                    for p, i in enumerate(conf)]
            print(u"   combo=%s" % (combo,))
            for (i, d, smv, mv) in devs:
                print(u"     domino %s: swap=%s -> %s" % (d, smv, mv))
                key = (d, smv, mv)
                dev_stats[key] = dev_stats.get(key, 0) + 1
        print()
    print(u"B类可修复: %d / %d" % (n_solved, len(catB)))
    print(u"偏差聚合 (domino, swap_mv, 实际mv -> 次数):")
    for key in sorted(dev_stats.keys(), key=str):
        print(u"  %s -> %d 次" % (key, dev_stats[key]))


if __name__ == "__main__":
    main()
