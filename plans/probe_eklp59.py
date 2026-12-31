# -*- coding: utf-8 -*-
r"""
probe_eklp59: corrected PERPENDICULAR slide — full chirality sweep (dh,dv) in {±1}^2.

Rule: each domino moves PERPENDICULAR to its long axis by one unit.
  H domino (cells share i): p = left cell.  black-left -> mv=(dh,0); black-right -> mv=(-dh,0)
  V domino (cells share j): p = top cell.   black-top  -> mv=(0,dv); black-bottom -> mv=(0,-dv)
3 colorings x 4 pairings = 12 variants.

n=1 hand-derived expectation: fixed_even + (dh,dv)=(-1,-1) should PASS:
  all-H tiling -> (D1 up, D2 down): holes = exactly 2 disjoint 2x2 blocks, unique cover -> 4 fillings
  all-V tiling -> (D1' left, D2' right): same -> 4 fillings; total 8 = A(2). 
Strict criterion: holes admit EXACTLY ONE exact cover by 2x2 blocks (any block count).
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

PAIRINGS = {(dh, dv) for dh in (-1, 1) for dv in (-1, 1)}


def perm_move(d, colorf, dh, dv, n):
    (p, q) = sorted(d)
    if p[0] == q[0]:  # horizontal: p = left cell
        if colorf(p[0], p[1], n):
            return (dh, 0)
        return (-dh, 0)
    else:  # vertical: p = top cell
        if colorf(p[0], p[1], n):
            return (0, dv)
        return (0, -dv)


def shuffle_tiling(t, colorf, dh, dv, n, Cn1):
    kept = []
    ndel = 0
    for d in t:
        mv = perm_move(d, colorf, dh, dv, n)
        img = frozenset((a[0] + mv[0], a[1] + mv[1]) for a in d)
        if img <= Cn1:
            kept.append(img)
        else:
            ndel += 1
    if not kept:
        return (False, ndel, None, None)
    occupied = frozenset().union(*kept)
    if len(occupied) != 2 * len(kept):
        return (False, ndel, None, None)  # collision
    holes = Cn1 - occupied
    sols = exact_cover_2x2(holes)
    if len(sols) != 1:
        return (False, ndel, None, None)
    return (True, ndel, sols[0], kept)


def main():
    maxn = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    Tn1_cache = {}
    for cname, colorf in sorted(COLORINGS.items()):
        for (dh, dv) in sorted(PAIRINGS):
            name = u"%s/(%+d,%+d)" % (cname, dh, dv)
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
                dels = {}
                blocks_hist = {}
                for t in Tn:
                    ok, ndel, blocks, kept = shuffle_tiling(t, colorf, dh, dv, n, Cn1)
                    if not ok:
                        continue
                    n_ok += 1
                    dels[ndel] = dels.get(ndel, 0) + 1
                    m = len(blocks)
                    blocks_hist[m] = blocks_hist.get(m, 0) + 1
                    for f in fillings(blocks):
                        all_imgs.append(frozenset(list(kept) + list(f)))
                total = len(all_imgs)
                uniq = len(set(all_imgs))
                bijective = (uniq == len(Tn1) and set(all_imgs) == set(Tn1))
                stages.append(u"n=%d: ok=%d/%d del=%s blocks=%s fill=%d uniq=%d bij=%s" % (
                    n, n_ok, len(Tn), sorted(dels.items()), sorted(blocks_hist.items()),
                    total, uniq, bijective))
                if n_ok != len(Tn) or not bijective:
                    alive = False
                    break
            tag = u"*** ALIVE ***" if alive else u"FAIL"
            print(u"%-22s %s | %s" % (name, tag, u" ; ".join(stages)))


if __name__ == "__main__":
    main()
