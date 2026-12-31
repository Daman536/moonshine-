# -*- coding: utf-8 -*-
r"""
probe_eklp58: parity-keyed PERPENDICULAR slide (the classic EKLP formulation).

Rule family: each domino moves PERPENDICULAR to its long axis, one cell,
direction determined by which side the BLACK cell is on (checkerboard coloring):
  horizontal {(i,j),(i,j+1)}: black left -> mv=(dh,0); black right -> mv=(-dh,0)
  vertical   {(i,j),(i+1,j)}: black top  -> mv=(0,dv); black bottom -> mv=(0,-dv)
4 pairings (dh,dv) x 3 colorings (fixed-even, fixed-odd, n-even) = 12 variants.

Deletion: dominoes whose image leaves AD(n+1) are DELETED (cells become holes).
Check per tiling: kept images collision-free; holes exactly coverable by 2x2 blocks.
Global: all fillings across tilings must biject with T(n+1).
"""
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
            sols.append(tuple(sorted(chosen, key=sorted)))
            return
        c = min(rem)
        for b in blocks:
            if c in b and b <= rem:
                rec(rem - b, chosen | {b})

    rec(frozenset(hs), set())
    return sols


def fillings(blocks):
    """All images from filling each 2x2 block in 2 ways."""
    per = []
    for b in blocks:
        bs = sorted(b)
        (i, j) = bs[0]
        per.append([(frozenset(((i, j), (i, j + 1))), frozenset(((i, j + 1), (i + 1, j + 1))))] if False else None)
    # simpler: block cells sorted; two fills: horizontal pair rows, or vertical pair cols
    per = []
    for b in blocks:
        bs = sorted(b)
        (i, j) = bs[0]
        h1 = frozenset(((i, j), (i, j + 1)))
        h2 = frozenset(((i + 1, j), (i + 1, j + 1)))
        v1 = frozenset(((i, j), (i + 1, j)))
        v2 = frozenset(((i, j + 1), (i + 1, j + 1)))
        per.append([(h1, h2), (v1, v2)])
    out = [frozenset()]
    for opts in per:
        out = [frozenset(list(s) + list(pair)) for s in out for pair in opts]
    return out


COLORINGS = {
    "fixed_even": lambda i, j, n: (i + j) % 2 == 0,
    "fixed_odd": lambda i, j, n: (i + j) % 2 == 1,
    "n_even": lambda i, j, n: (i + j + n) % 2 == 0,
}

# pairing: (dh, dv): H black-left mv=(dh,0); V black-top mv=(0,dv)
PAIRINGS = {1: (1, 0), 2: (-1, 0), 3: (1, 1), 4: (-1, 1)}
# P1: HL down, VT left; P2: HL up, VT right; P3: HL down, VT right; P4: HL up, VT left


def perm_move(d, colorf, dh, dv, n):
    (p, q) = sorted(d)
    if p[0] == q[0]:  # horizontal
        # black cell?
        bp = colorf(p[0], p[1], n)
        # bp True -> p is black. p is left cell (smaller j since sorted)
        if bp:
            return (dh, 0)
        else:
            return (-dh, 0)
    else:  # vertical
        bp = colorf(p[0], p[1], n)  # p is top cell
        if bp:
            return (0, dv)
        else:
            return (0, -dv)


def shuffle_tiling(t, colorf, dh, dv, n, Cn1):
    """Returns (ok, deleted_count, m_blocks, images_set) or (False,...)."""
    kept_imgs = []
    ndel = 0
    for d in t:
        mv = perm_move(d, colorf, dh, dv, n)
        img = frozenset((a[0] + mv[0], a[1] + mv[1]) for a in d)
        if img <= Cn1:
            kept_imgs.append(img)
        else:
            ndel += 1
    occupied = frozenset().union(*kept_imgs) if kept_imgs else frozenset()
    if len(occupied) != 2 * len(kept_imgs):
        return (False, ndel, 0, None)  # collision
    holes = Cn1 - occupied
    sols = exact_cover_2x2(holes)
    if not sols:
        return (False, ndel, 0, None)
    return (True, ndel, len(sols[0]), sols)


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    Tn1_cache = {}
    for cname, colorf in sorted(COLORINGS.items()):
        for pid, (dh, dv) in sorted(PAIRINGS.items()):
            name = u"%s/P%d" % (cname, pid)
            stages = []
            alive = True
            for n in range(1, maxn + 1):
                Tn = all_tilings(n)
                if n + 1 not in Tn1_cache:
                    Tn1_cache[n + 1] = all_tilings(n + 1)
                Tn1 = Tn1_cache[n + 1]
                Cn1 = set(cells2(n + 1))
                n_ok = 0
                all_imgs = []
                dels = set()
                for t in Tn:
                    ok, ndel, m, sols = shuffle_tiling(t, colorf, dh, dv, n, Cn1)
                    if not ok:
                        continue
                    n_ok += 1
                    dels.add(ndel)
                    for sol in sols:
                        all_imgs.extend(fillings(sol))
                total = len(all_imgs)
                uniq = len(set(all_imgs))
                bijective = (uniq == len(Tn1) and set(all_imgs) == set(Tn1))
                stages.append(u"n=%d: 合法=%d/%d 删除分布=%s 填充=%d 唯一=%d 双射=%s" % (
                    n, n_ok, len(Tn), sorted(dels), total, uniq, bijective))
                if n_ok != len(Tn) or not bijective:
                    alive = False
                    break
            tag = u"*** ALIVE ***" if alive else u"FAIL"
            print(u"%-22s %s | %s" % (name, tag, u" ; ".join(stages)))


if __name__ == "__main__":
    main()
