# -*- coding: utf-8 -*-
"""
probe_eklp34: 真 EKLP 候选机制 — 半 domino 分裂滑动.

机制 (候选): 每个 domino (黑半 b, 白半 w) 拆成两个半 domino:
  黑半移动 v = rot(w - b), 白半移动 -v (rot = 顺时针或逆时针 90 度).
  两个半 domino 垂直于 domino 轴、方向相反地分开.
之后:
  1) 移动后的半 domino 须两两不同格、都落在 AD_{n+1};
  2) 孔洞 = AD_{n+1} \ 半集合, 恰有唯一划分成 n+1 个 2x2 块;
  3) 重配对: 每个移动后的黑半须恰与一个相邻白半相邻 (强制配对);
  4) 每个 2x2 孔 2 种填法 -> 2^(n+1) 像;
  5) 全局: 所有像两两不同且恰为 T_{n+1}.

穷举: 相位 (黑=(i+j+n)偶 / 奇) x 旋转方向 (CW/CCW), 对 n=1,2,3 验证.
若某组合全部 PASS 且无任何特例, 即为真正的 EKLP 机制.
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


def rot_cw(v):
    return (v[1], -v[0])


def rot_ccw(v):
    return (-v[1], v[0])


def split_halves(t, n, phase, rotfn):
    """返回 (blacks, whites): 移动后的黑半、白半坐标列表; 或 None (出错)."""
    blacks, whites = [], []
    for d in t:
        a, b = sorted(d)
        if (a[0] + a[1] + phase) % 2 == 0:
            blk, wht = a, b
        else:
            blk, wht = b, a
        v = rotfn((wht[0] - blk[0], wht[1] - blk[1]))
        blacks.append((blk[0] + v[0], blk[1] + v[1]))
        whites.append((wht[0] - v[0], wht[1] - v[1]))
    return blacks, whites


def forced_pairing(blacks, whites):
    """每个黑半须恰有一个相邻白半, 且配对是完美匹配. 返回 domino 列表或 None."""
    wset = set(whites)
    if len(wset) != len(whites):
        return None
    pairs = []
    used_w = set()
    for b in blacks:
        nbrs = [w for w in ((b[0] + 1, b[1]), (b[0] - 1, b[1]),
                            (b[0], b[1] + 1), (b[0], b[1] - 1)) if w in wset]
        if len(nbrs) != 1:
            return None
        if nbrs[0] in used_w:
            return None
        used_w.add(nbrs[0])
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


def verify(n, phase, rotfn, verbose=False):
    Tn = all_tilings(n)
    Tn1 = set(all_tilings(n + 1))
    Cn1 = set(cells2(n + 1))
    all_imgs = []
    ok = True
    for ti, t in enumerate(Tn):
        res = split_halves(t, n, phase, rotfn)
        if res is None:
            ok = False
            continue
        blacks, whites = res
        if len(set(blacks)) != len(blacks) or len(set(whites)) != len(whites):
            if verbose:
                print(u"  铺法 #%d: 黑半或白半重叠" % ti)
            ok = False
            continue
        if not set(blacks) <= Cn1 or not set(whites) <= Cn1:
            if verbose:
                print(u"  铺法 #%d: 出界" % ti)
            ok = False
            continue
        holes = Cn1 - set(blacks) - set(whites)
        sols = exact_cover_2x2(holes)
        good = [s for s in sols if len(s) == n + 1]
        if len(good) != 1:
            if verbose:
                print(u"  铺法 #%d: 孔洞划分数 = %d" % (ti, len(good)))
            ok = False
            continue
        pairs = forced_pairing(blacks, whites)
        if pairs is None:
            if verbose:
                print(u"  铺法 #%d: 重配对不唯一/不完美" % ti)
            ok = False
            continue
        all_imgs.extend(images_of(pairs, good[0]))
    uniq = set(all_imgs)
    bijective = (len(all_imgs) == len(Tn1)) and (uniq == Tn1)
    if verbose:
        print(u"n=%d: 合法=%s 像=%d 去重=%d 期望=%d 双射=%s" %
              (n, ok, len(all_imgs), len(uniq), len(Tn1), bijective))
    return ok and bijective


def main():
    for pname, phase in (("phase0(black=(i+j+n)even)", 0), ("phase1", 1)):
        for rname, rotfn in (("CW", rot_cw), ("CCW", rot_ccw)):
            r1 = verify(1, phase, rotfn)
            r2 = verify(2, phase, rotfn, verbose=not r1)
            r3 = verify(3, phase, rotfn, verbose=not r2)
            print(u"%s %s: n1=%s n2=%s n3=%s" %
                  (pname, rname, "PASS" if r1 else "FAIL",
                   "PASS" if r2 else "FAIL", "PASS" if r3 else "FAIL"))


if __name__ == "__main__":
    main()
