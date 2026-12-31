# -*- coding: utf-8 -*-
"""Debug: why does valid_assignments return 0 for every tiling?"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe_eklp6 import all_tilings, arrow_bw, count_tilings, DIRS8
from make_aztec_figs import aztec_cells

C1 = frozenset(aztec_cells(1))
T1 = all_tilings(C1)
print('cells n=1:', sorted(C1))
print('tilings n=1:', len(T1))
T = sorted(T1, key=lambda t: sorted(map(sorted, t)))[0]
print('tiling:', [sorted(d) for d in T])

C2 = frozenset(aztec_cells(2))
print('AD(2) size:', len(C2), ' cells:', sorted(C2))

# manual enumeration for this tiling
dominoes = sorted(T, key=lambda d: sorted(d))
print('domino count:', len(dominoes))

for idx, d in enumerate(dominoes):
    a, b = tuple(d)
    ad, blk, wht = arrow_bw(d)
    print('domino %d: %s  arrow=%s black=%s white=%s' % (idx, sorted(d), ad, blk, wht))
    for (di, dj) in DIRS8:
        na, nb = (a[0]+di, a[1]+dj), (b[0]+di, b[1]+dj)
        inside = na in C2 and nb in C2
        holes = C2 - {na, nb}
        cnt = count_tilings(holes)
        tag = 'OK' if (inside and cnt == 4) else ''
        print('   disp=%s na=%s nb=%s inside=%s holes_tilings=%d %s'
              % ((di, dj), na, nb, inside, cnt, tag))
