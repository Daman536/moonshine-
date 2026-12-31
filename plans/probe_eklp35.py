# -*- coding: utf-8 -*-
r"""
probe_eklp35: 真 EKLP 机制 — 黑白半体沿轴滑动 + 重配对.

机制: 每个 domino 拆成黑半 b 与白半 w (棋盘染色).
  黑半沿 y 轴移动: j>=0 (即中心 y=j+0.5>0) 则向北 (0,1), j<=-1 则向南 (0,-1);
  白半沿 x 轴移动: i>=0 则向东 (1,0), i<=-1 则向西 (-1,0).
(以及所有变体: 黑沿 x / 白沿 y; 朝向原点 / 背离原点.)

之后:
  1) 头集合 (所有移动后的半) 两两不同且都在 AD_{n+1};
  2) 每个黑半恰与一个相邻白半相邻 (曼哈顿距离 1), 且配对完美 (强制);
  3) 孔洞 = AD_{n+1} \ 头集合, 恰唯一划分成 n+1 个 2x2 块;
  4) 每块 2 填法 -> 2^(n+1) 像; 全局两两不同且恰为 T_{n+1}.

8 个变体 x n=1..3 全测.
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


def move_halves(t, black_axis_y, black_outward, white_outward):
    """black_axis_y: 黑半沿 y (True) 或 x (False).
    outward=True: 远离原点; False: 朝向原点.
    返回 (blacks, whites) 移动后坐标列表."""
    blacks, whites = [], []
    for d in t:
        a, b = sorted(d)
        # 黑半: (i+j) 偶的格 (中心 (i+0.5, j+0.5), i+j 偶 <=> i+0.5+j+0.5 整数...
        # 棋盘染色: 用 (i+j) 偶做黑)
        if (a[0] + a[1]) % 2 == 0:
            blk, wht = a, b
        else:
            blk, wht = b, a
        for (cell, is_black) in ((blk, True), (wht, False)):
            i, j = cell
            if is_black:
                if black_axis_y:
                    pos, mv_pos, mv_neg = j, (0, 1), (0, -1)
                else:
                    pos, mv_pos, mv_neg = i, (1, 0), (-1, 0)
            else:
                if black_axis_y:
                    pos, mv_pos, mv_neg = i, (1, 0), (-1, 0)
                else:
                    pos, mv_pos, mv_neg = j, (0, 1), (0, -1)
            # pos = 沿该轴的坐标 (半整数意义: pos>=0 表示中心 > 0)
            if black_outward if is_black else white_outward:
                mv = mv_pos if pos >= 0 else mv_neg
            else:
                mv = mv_pos if pos < 0 else mv_neg
            if is_black:
                blacks.append((i + mv[0], j + mv[1]))
            else:
                whites.append((i + mv[0], j + mv[1]))
    return blacks, whites


def pair_up(blacks, whites):
    """每个黑半恰有一个相邻白半, 完美匹配. 返回 domino 列表或 None."""
    wset = set(whites)
    if len(wset) != len(whites) or len(set(blacks)) != len(blacks):
        return None
    pairs = []
    used = set()
    for b in blacks:
        nbrs = [w for w in ((b[0] + 1, b[1]), (b[0] - 1, b[1]),
                            (b[0], b[1] + 1), (b[0], b[1] - 1)) if w in wset]
        if len(nbrs) != 1 or nbrs[0] in used:
            return None
        used.add(nbrs[0])
        pairs.append(frozenset((b, nbrs[0])))
    return pairs


def images_of(pairs, blocks):
    opts = []
    for blk in sorted(blocks, key=sorted):
        (i, j) = min(blk)
        opts.append([[frozenset(((i, j), (i + 1, j))),
                      frozenset(((i, j + 1), (i + 1, j + 1)))],
                     [frozenset(((i, j), (i, j + 1))),
                      frozenset(((i + 1, j), (i + 1, j + 1)))]])
    outs = []
    for combo in itertools.product(*opts):
        outs.append(frozenset(pairs) | frozenset(itertools.chain(*combo)))
    return outs


def verify(n, black_axis_y, black_outward, white_outward, verbose=False):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    ok = True
    for ti, t in enumerate(Tn):
        blacks, whites = move_halves(t, black_axis_y, black_outward, white_outward)
        if len(set(blacks)) != len(blacks) or len(set(whites)) != len(whites):
            if verbose and ti < 3:
                print(u"  铺法#%d: 半体重叠" % ti)
            ok = False
            continue
        if not set(blacks) <= Cn1 or not set(whites) <= Cn1:
            if verbose and ti < 3:
                print(u"  铺法#%d: 出界" % ti)
            ok = False
            continue
        pairs = pair_up(blacks, whites)
        if pairs is None:
            if verbose and ti < 3:
                print(u"  铺法#%d: 重配对失败" % ti)
            ok = False
            continue
        holes = Cn1 - set(blacks) - set(whites)
        sols = exact_cover_2x2(holes)
        good = [s for s in sols if len(s) == n + 1]
        if len(good) != 1:
            if verbose and ti < 3:
                print(u"  铺法#%d: 孔洞划分=%d" % (ti, len(good)))
            ok = False
            continue
        all_imgs.extend(images_of(pairs, good[0]))
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    return ok and bijective, len(all_imgs), len(uniq), len(Tn1)


def main():
    for bay in (True, False):
        for bo in (True, False):
            for wo in (True, False):
                r1 = verify(1, bay, bo, wo)
                r2 = verify(2, bay, bo, wo, verbose=not r1[0])
                r3 = verify(3, bay, bo, wo, verbose=not r2[0])
                print(u"黑沿%s 外%s / 白外%s: n1=%s n2=%s n3=%s" %
                      ("y" if bay else "x",
                       "离" if bo else "向", "离" if wo else "向",
                       "PASS" if r1[0] else "FAIL",
                       "PASS" if r2[0] else "FAIL",
                       "PASS" if r3[0] else "FAIL"))


if __name__ == "__main__":
    main()
