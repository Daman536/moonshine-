"""
Fast exact enumeration of domino tilings of the Aztec diamond AZ(n), n = 1..10.

Region (from workspace/problem.md): cell (i,j) = [i,i+1] x [j,j+1] is in AZ(n) iff
its center satisfies |x| + |y| <= n, i.e. |2i+1| + |2j+1| <= 2n.

Three independent methods:

  (A) count_transfer   -- column transfer matrix, state = bitmask of cells of the
                          current column already covered by a horizontal domino
                          arriving from the left.  Exact, works to n = 10.
  (B) count_backtrack  -- naive backtracking on the lexicographically first free
                          cell.  Independent of (A).  Feasible to n = 6.
  (C) count_kasteleyn  -- |det K_n| where K_n is the Kasteleyn (signed bipartite
                          adjacency) matrix of the grid graph of AZ(n), with the
                          signing: a vertical edge whose LOWER endpoint is white
                          gets -1, all other edges +1.  Computed by exact integer
                          Bareiss elimination (no floating point).  Independent of
                          (A) and (B).

Region sanity checks (area, row count, row-width sequence) are printed explicitly,
because (A) and (B) share cells_of(n) and so their agreement does not validate the
region model.

Usage:  python count_tilings_fast.py [NMAX] [--backtrack-max K]
"""

import sys
from functools import lru_cache


# ---------------------------------------------------------------- region model
def cells_of(n):
    return {(i, j)
            for i in range(-n, n)
            for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def region_sanity(n):
    cells = cells_of(n)
    widths = {}
    for (i, j) in cells:
        widths[j] = widths.get(j, 0) + 1
    rows = sorted(widths)
    seq = [widths[j] for j in rows]
    expected = list(range(2, 2 * n + 1, 2)) + list(range(2 * n, 0, -2))
    return {
        "area": len(cells),
        "area_ok": len(cells) == 2 * n * (n + 1),
        "nrows": len(rows),
        "nrows_ok": len(rows) == 2 * n,
        "row_widths": seq,
        "row_widths_ok": seq == expected,
    }


# ------------------------------------------------------- (A) column transfer
def count_transfer(n):
    cells = cells_of(n)
    cols = sorted({i for (i, j) in cells})
    col_rows = {i: sorted(j for (ii, j) in cells if ii == i) for i in cols}
    jmin = min(j for (i, j) in cells)
    jmax = max(j for (i, j) in cells)
    masks = []
    for i in cols:
        m = 0
        for j in col_rows[i]:
            m |= 1 << (j - jmin)
        masks.append(m)
    ncols = len(cols)

    @lru_cache(maxsize=None)
    def fill(ci, incoming):
        if ci == ncols:
            return 1 if incoming == 0 else 0
        full = masks[ci]
        if incoming & ~full:
            return 0
        rest = full & ~incoming
        total = 0

        def rec(covered, outgoing):
            nonlocal total
            rem = rest & ~covered
            if rem == 0:
                total += fill(ci + 1, outgoing)
                return
            b = rem & -rem
            j = b.bit_length() - 1 + jmin
            # vertical domino (i,j)-(i,j+1)
            if (rest >> (j + 1 - jmin)) & 1:
                rec(covered | b | (1 << (j + 1 - jmin)), outgoing)
            # horizontal domino (i,j)-(i+1,j)
            if ci + 1 < ncols and (cols[ci] + 1, j) in cells:
                rec(covered | b, outgoing | (1 << (j - jmin)))

        rec(0, 0)
        return total

    return fill(0, 0)


# ---------------------------------------------------------- (B) backtracking
def count_backtrack(n):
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


# ------------------------------------------------- (C) Kasteleyn / Bareiss det
def kasteleyn_matrix(n):
    """Signed bipartite adjacency matrix of the grid graph of AZ(n).

    Vertices: cells of AZ(n).  Bipartition by parity of i+j (white = even).
    Edge between grid-adjacent cells u,v.  Sign rule: a VERTICAL edge whose
    lower endpoint is white gets -1; every other edge gets +1.
    Returns (K, white_list, black_list) with K of shape (W, B).
    """
    cells = cells_of(n)
    white = sorted(c for c in cells if (c[0] + c[1]) % 2 == 0)
    black = sorted(c for c in cells if (c[0] + c[1]) % 2 == 1)
    widx = {c: k for k, c in enumerate(white)}
    bidx = {c: k for k, c in enumerate(black)}
    K = [[0] * len(black) for _ in range(len(white))]
    for (i, j) in white:
        for (di, dj) in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nb = (i + di, j + dj)
            if nb in bidx:
                sign = 1
                if di == 0:  # vertical edge
                    lower = (i, j) if j < nb[1] else nb
                    if (lower[0] + lower[1]) % 2 == 0:  # lower endpoint white
                        sign = -1
                K[widx[(i, j)]][bidx[nb]] = sign
    return K, white, black


def det_bareiss(M):
    """Exact integer determinant by fraction-free Bareiss elimination."""
    A = [row[:] for row in M]
    n = len(A)
    if n == 0:
        return 1
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            piv = None
            for r in range(k + 1, n):
                if A[r][k] != 0:
                    piv = r
                    break
            if piv is None:
                return 0
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) // prev
        prev = A[k][k]
        for i in range(k + 1, n):
            A[i][k] = 0
    return sign * A[n - 1][n - 1]


def count_kasteleyn(n):
    K, white, black = kasteleyn_matrix(n)
    assert len(white) == len(black), (len(white), len(black))
    return abs(det_bareiss(K)), len(white)


# ---------------------------------------------------------------------- main
def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    nmax = int(args[0]) if args else 10
    bmax = 6
    for a in sys.argv[1:]:
        if a.startswith("--backtrack-max"):
            bmax = int(a.split("=")[1])

    print("=== Region sanity checks (cell-center condition |2i+1|+|2j+1| <= 2n) ===")
    for n in range(1, nmax + 1):
        s = region_sanity(n)
        print(f"n={n:2d} area={s['area']:4d} area_ok={s['area_ok']} "
              f"nrows={s['nrows']:2d} nrows_ok={s['nrows_ok']} "
              f"row_widths_ok={s['row_widths_ok']}")
        if n <= 3:
            print(f"      row widths = {s['row_widths']}")

    print()
    print("=== Tiling counts: three independent methods ===")
    hdr = (f"{'n':>3} {'transfer':>22} {'backtrack':>22} {'|det K_n|':>22} "
           f"{'2^(n(n+1)/2)':>22} {'all agree':>9}")
    print(hdr)
    all_ok = True
    for n in range(1, nmax + 1):
        t = count_transfer(n)
        b = count_backtrack(n) if n <= bmax else None
        k, nwhite = count_kasteleyn(n)
        formula = 2 ** (n * (n + 1) // 2)
        vals = [t, k] + ([b] if b is not None else [])
        ok = all(v == formula for v in vals)
        all_ok = all_ok and ok
        print(f"{n:3d} {t:22d} {str(b):>22} {k:22d} {formula:22d} {str(ok):>9}")
    print()
    print(f"ALL MATCH 2^(n(n+1)/2) for n=1..{nmax}: {all_ok}")


if __name__ == "__main__":
    main()
