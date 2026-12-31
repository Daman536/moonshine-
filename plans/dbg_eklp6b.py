# -*- coding: utf-8 -*-
"""Debug 2: replicate valid_assignments recursion for n=1 tiling #1."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe_eklp6 import all_tilings, arrow_bw, count_tilings, DIRS8
from make_aztec_figs import aztec_cells

C1 = frozenset(aztec_cells(1))
C2 = frozenset(aztec_cells(2))
T1 = sorted(all_tilings(C1), key=lambda t: sorted(map(sorted, t)))
T = T1[0]
dominoes = sorted(T, key=lambda d: sorted(d))
want = 2 ** 2  # = 4

found = []
def rec(idx, disp, placed):
    if idx == len(dominoes):
        holes = set(C2) - placed
        cnt = count_tilings(holes)
        print('LEAF: disp=%s holes=%d cnt=%d%s' % (
            {tuple(sorted(k)): v for k, v in disp.items()}, len(holes), cnt,
            ' <== MATCH' if cnt == want else ''))
        if cnt == want:
            found.append((dict(disp), cnt))
        return
    d = dominoes[idx]
    a, b = tuple(d)
    for (di, dj) in DIRS8:
        na, nb = (a[0]+di, a[1]+dj), (b[0]+di, b[1]+dj)
        if na in C2 and nb in C2 and na not in placed and nb not in placed:
            nd = dict(disp)
            nd[d] = (di, dj)
            rec(idx+1, nd, placed | {na, nb})

rec(0, {}, frozenset())
print('found:', len(found))
