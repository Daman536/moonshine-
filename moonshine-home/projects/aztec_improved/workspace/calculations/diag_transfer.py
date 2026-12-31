"""
Diagnose why level_transfer_dp.py returns 0.

Hypothesis: the DP's "need_left must be covered by column level u" constraint is
wrong.  A row level t is adjacent to column levels t-1 and t+1.  When we process
column level u, the row level u-1 is adjacent to u-2 and u.  So rows of level
u-1 could have been matched by column level u-2 (already processed) -- that is
the state -- and the rest MUST be matched by u.  That part is right.

But: the row level u+1 is adjacent to u and u+2.  Rows of u+1 matched by u go
into the state.  Fine.

The bug is likely the very first column level: for u = first col level, left_rl
= u-1 which is the first row level, and need_left = all of it.  That's right.

Let's just print the per-level trace for n=1 and n=2.
"""
import sys
sys.path.insert(0, "workspace/calculations")
from level_transfer_dp import build_B, build_levels


def trace(n):
    B, rows, cols, ts, levels = build_B(n)
    print(f"--- n={n} ---")
    print(f"ts = {ts}")
    for t in ts:
        print(f"  level t={t}: size={len(levels[t])} cells={sorted(levels[t])}")
    row_levels = [t for t in ts if t % 2 == 0]
    col_levels = [t for t in ts if t % 2 == 1]
    print(f"  row_levels (even t) = {row_levels}")
    print(f"  col_levels (odd t)  = {col_levels}")
    print(f"  #rows={len(rows)} #cols={len(cols)}")
    # adjacency of each column level to row levels
    row_of = {}
    for t in row_levels:
        for c in levels[t]:
            row_of[c] = t
    for u in col_levels:
        touch = {}
        for c in levels[u]:
            i, j = c
            for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nb = (i + di, j + dj)
                if nb in row_of:
                    touch.setdefault(row_of[nb], []).append(nb)
        print(f"  col level u={u}: touches row levels {sorted(touch)} "
              f"with counts { {k: len(v) for k, v in sorted(touch.items())} }")
    print()


for n in (1, 2, 3):
    trace(n)
