# -*- coding: utf-8 -*-
r"""
probe_eklp72: differential debug - phase-0 swap rule at n=2.
probe_eklp62 says bij=True; probe_eklp71 says dead. Find the discrepancy.
"""
from itertools import product


def cells2(n):
    return [(i, j) for i in range(-n, n + 1) for j in range(-n, n + 1)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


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


def swap_mv(d, n):
    blk = wht = None
    for c in d:
        if (c[0] + c[1] + n) % 2 == 0:
            blk = c
        else:
            wht = c
    return (wht[1] - blk[1], wht[0] - blk[0])


def img_of(d, mv):
    return frozenset((a[0] + mv[0], a[1] + mv[1]) for a in d)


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
        (r, c) = bs[0]
        per.append([(frozenset(((r, c), (r, c + 1))), frozenset(((r + 1, c), (r + 1, c + 1)))),
                    (frozenset(((r, c), (r + 1, c))), frozenset(((r, c + 1), (r + 1, c + 1))))])
    out = [frozenset()]
    for o in per:
        out = [frozenset(list(s) + list(pair)) for s in out for pair in o]
    return out


n = 2
T = all_tilings(n)
Cn1 = frozenset(cells2(n + 1))
Tn1 = all_tilings(n + 1)
print(u"T(2)=%d T(3)=%d" % (len(T), len(Tn1)))
all_imgs = []
for t in T:
    doms = sorted(t, key=sorted)
    imgs = [img_of(d, swap_mv(d, n)) for d in doms]
    # stuck pairs
    stuck = []
    for i in range(len(doms)):
        for j in range(i + 1, len(doms)):
            if imgs[i] == frozenset(doms[j]) and imgs[j] == frozenset(doms[i]):
                stuck.append((i, j))
    final = list(imgs)
    for (i, j) in stuck:
        blk = doms[i] | doms[j]
        bs = sorted(blk)
        ci = (bs[0][0] + bs[3][0]) / 2.0
        cj = (bs[0][1] + bs[3][1]) / 2.0
        dl = (1 if ci > 0 else -1, 1 if cj > 0 else -1)
        final[i] = img_of(doms[i], dl)
        final[j] = img_of(doms[j], dl)
    occ = frozenset().union(*final)
    ok_occ = (len(occ) == 2 * len(doms)) and occ <= Cn1
    holes = Cn1 - occ
    sols = exact_cover_2x2(holes)
    sols3 = [s for s in sols if len(s) == n + 1]
    print(u"tiling: stuck=%d occ_ok=%s holes=%d covers_all=%d covers_n1=%d"
          % (len(stuck), ok_occ, len(holes), len(sols), len(sols3)))
    if len(sols) == 1:
        moved = frozenset(final)
        for f in fillings(sols[0]):
            im = moved | f
            all_imgs.append(im)
            if im not in Tn1 and len(all_imgs) <= 200:
                pass
print(u"all_imgs=%d uniq=%d inT3=%d bij=%s"
      % (len(all_imgs), len(set(all_imgs)),
         sum(1 for im in all_imgs if im in set(Tn1)),
         len(set(all_imgs)) == len(Tn1) and set(all_imgs) == set(Tn1)))
# what do the missing T(3) tilings look like, and what extra images appear?
missing = set(Tn1) - set(all_imgs)
extra = set(all_imgs) - set(Tn1)
print(u"missing=%d extra=%d" % (len(missing), len(extra)))
for im in list(extra)[:3]:
    occ = frozenset().union(*im)
    holes = Cn1 - occ
    print(u"  extra img: |img|=%d doms=%d holes=%d" % (len(im), len(im), len(holes)))
