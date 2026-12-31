"""
Pin down the real adjacency.  For n=1 print the full B matrix and the
cell-level adjacency, so we can see exactly which row cells each column cell
touches, and why the 'touch' counts in diag_transfer.py were 2 for a level of
size 1.
"""
import sys
sys.path.insert(0, "workspace/calculations")
from level_transfer_dp import build_B


def show(n):
    B, rows, cols, ts, levels = build_B(n)
    print(f"=== n={n} ===")
    print("rows (white, i+j even):")
    for k, c in enumerate(rows):
        print(f"  r{k}: {c}  level={c[0]+c[1]}")
    print("cols (black, i+j odd):")
    for k, c in enumerate(cols):
        print(f"  c{k}: {c}  level={c[0]+c[1]}")
    print("B =")
    for k, r in enumerate(rows):
        print("  " + "".join(str(x) for x in B[k]))
    print()
    # cell-level adjacency
    cidx = {c: k for k, c in enumerate(cols)}
    for k, (i, j) in enumerate(rows):
        nbrs = []
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (i + di, j + dj)
            if nb in cidx:
                nbrs.append((nb, cidx[nb]))
        print(f"  row {k} {(i,j)} -> cols {nbrs}")
    print()


for n in (1, 2):
    show(n)
