"""
Independent exact enumeration of domino tilings of the Aztec diamond AZ(n).

Region definition (from workspace/problem.md):
  AZ(n) = set of unit cells whose centers (x,y) satisfy |x| + |y| <= n.
  Equivalently, with cell (i,j) := [i,i+1] x [j,j+1] having center (i+1/2, j+1/2):
      |2i+1| + |2j+1| <= 2n.
  Row widths from top to bottom are 2,4,...,2n,2n,...,4,2  (2n rows, 2n(n+1) cells).

Two fully independent counting methods are implemented:
  (A) transfer matrix over columns, state = bitmask of cells in the current column
      already covered by a horizontal domino coming from the previous column.
  (B) naive backtracking: repeatedly take the lexicographically first uncovered
      cell and try to place a domino covering it (right or up neighbour).

Both use the SAME cells_of(n) function, so agreement checks the transfer /
backtracking logic but NOT the region model.  Region sanity checks (area,
AZ(1) = 2x2 block, row widths) are therefore run explicitly and printed.

Usage:  python count_tilings.py [NMAX]
"""

import sys
from functools import lru_cache


def cells_of(n):
    """Return the set of cells (i,j) of AZ(n) under the cell-center condition."""
    cells = set()
    for i in range(-n, n):
        for j in range(-n, n):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                cells.add((i, j))
    return cells


def region_sanity(n):
    cells = cells_of(n)
    area = len(cells)
    # row widths: for each j, number of i with (i,j) in cells
    widths = {}
    for (i, j) in cells:
        widths[j] = widths.get(j, 0) + 1
    rows = sorted(widths)
    seq = [widths[j] for j in rows]
    expected = list(range(2, 2 * n + 1, 2)) + list(range(2 * n, 0, -2))
    return {
        "n": n,
        "area": area,
        "area_ok": area == 2 * n * (n + 1),
        "nrows": len(rows),
        "nrows_ok": len(rows) == 2 * n,
        "row_widths": seq,
        "row_widths_ok": seq == expected,
    }


def count_transfer(n):
    """Column transfer matrix count.  Columns i = -n .. n-1."""
    cells = cells_of(n)
    cols = sorted({i for (i, j) in cells})
    # rows present in each column, as a sorted list of j
    col_rows = {i: sorted(j for (ii, j) in cells if ii == i) for i in cols}
    # index rows globally: use j offset so masks are comparable across columns
    jmin = min(j for (i, j) in cells)
    jmax = max(j for (i, j) in cells)
    H = jmax - jmin + 1

    def mask_of(i):
        m = 0
        for j in col_rows[i]:
            m |= 1 << (j - jmin)
        return m

    masks = [mask_of(i) for i in cols]

    @lru_cache(maxsize=None)
    def fill(col_index, incoming):
        """Number of ways to fill column col_index given `incoming` cells already
        covered by horizontal dominoes from the previous column."""
        if col_index == len(cols):
            return 1 if incoming == 0 else 0
        full = masks[col_index]
        # incoming must be a subset of this column's cells
        if incoming & ~full:
            return 0
        # enumerate ways to cover the rest of this column with vertical dominoes
        # inside the column and horizontal dominoes sticking out to the right.
        rest = full & ~incoming
        total = 0
        # DFS over the lowest uncovered cell
        def rec(covered, outgoing):
            nonlocal total
            rem = rest & ~covered
            if rem == 0:
                total += fill(col_index + 1, outgoing)
                return
            # lowest set bit
            b = rem & -rem
            j = b.bit_length() - 1 + jmin
            # vertical domino: (i, j) and (i, j+1)
            if (cols[col_index], j + 1) in cells and not (covered >> (j + 1 - jmin)) & 1 \
                    and (rest >> (j + 1 - jmin)) & 1:
                rec(covered | b | (1 << (j + 1 - jmin)), outgoing)
            # horizontal domino: (i, j) and (i+1, j)
            if col_index + 1 < len(cols) and (cols[col_index] + 1, j) in cells:
                rec(covered | b, outgoing | (1 << (j - jmin)))
        rec(0, 0)
        return total

    return fill(0, 0)


def count_backtracking(n):
    """Naive backtracking: place a domino on the lexicographically first free cell."""
    cells = cells_of(n)
    order = sorted(cells)
    covered = set()
    total = 0

    def rec(k):
        nonlocal total
        while k < len(order) and order[k] in covered:
            k += 1
        if k == len(order):
            total += 1
            return
        i, j = order[k]
        for (di, dj) in ((1, 0), (0, 1)):
            nb = (i + di, j + dj)
            if nb in cells and nb not in covered:
                covered.add((i, j))
                covered.add(nb)
                rec(k + 1)
                covered.discard((i, j))
                covered.discard(nb)

    rec(0)
    return total


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    print("=== Region sanity checks ===")
    for n in range(1, nmax + 1):
        s = region_sanity(n)
        print(f"n={n:2d} area={s['area']:4d} area_ok={s['area_ok']} "
              f"nrows={s['nrows']:2d} nrows_ok={s['nrows_ok']} "
              f"row_widths_ok={s['row_widths_ok']}")
        if n <= 3:
            print(f"      row widths = {s['row_widths']}")

    print()
    print("=== Tiling counts ===")
    print(f"{'n':>3} {'transfer':>22} {'backtrack':>22} {'agree':>6} {'2^(n(n+1)/2)':>22} {'match':>6}")
    for n in range(1, nmax + 1):
        t = count_transfer(n)
        b = count_backtracking(n) if n <= 6 else None
        formula = 2 ** (n * (n + 1) // 2)
        agree = (b is None) or (t == b)
        print(f"{n:3d} {t:22d} {str(b):>22} {str(agree):>6} {formula:22d} {str(t == formula):>6}")


if __name__ == "__main__":
    main()
