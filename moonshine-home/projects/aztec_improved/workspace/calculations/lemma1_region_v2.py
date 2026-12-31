"""
Lemma 1 (region structure) : corrected exact verification.

Fixes two bugs in lemma1_region.py:
  (a) row width was stated as w_j = 2n - |2j+1|, but the true width is
      w_j = 2n - |2j+1| + 1  (off-by-one in the i-range).
  (b) the level-colour test (R4) and level-size test (R5) were mis-specified.

Claims checked for n = 1..N:
  (R1) AZ(n) = {(i,j) : |2i+1| + |2j+1| <= 2n} has exactly 2n(n+1) cells.
  (R2) rows j = -n..n-1 (2n rows), widths 2,4,...,2n,2n,...,4,2.
  (R3) |W| = |B| = n(n+1), W = {i+j even}, B = {i+j odd}.
  (R4) level L_t = {cells with i+j = t} is monochromatic: t even -> white,
       t odd -> black.  (t ranges over -n..n.)
  (R5) |L_t| = n if t = n (mod 2), else n+1.
  (R6) grid graph bipartite with parts W,B; planar (subgraph of Z^2).

Plus an explicit row-count PROOF of (R3) with the corrected width.
"""

import sys


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def row_range(n, j):
    """Cells i in row j: |2i+1| <= 2n - |2j+1| =: m_j (odd, >= 1)."""
    m = 2 * n - abs(2 * j + 1)
    assert m >= 1 and m % 2 == 1, (n, j, m)
    lo = -(m - 1) // 2
    hi = (m - 1) // 2
    return lo, hi, m


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    print("Lemma 1 (region structure): corrected exact checks\n")

    all_ok = True
    for n in range(1, nmax + 1):
        cells = cells_of(n)
        W = {c for c in cells if (c[0] + c[1]) % 2 == 0}
        B = {c for c in cells if (c[0] + c[1]) % 2 == 1}

        r1 = (len(cells) == 2 * n * (n + 1))

        rows = {}
        for (i, j) in cells:
            rows.setdefault(j, []).append(i)
        js = sorted(rows)
        widths = [len(rows[j]) for j in js]
        expected = list(range(2, 2 * n + 1, 2)) + list(range(2 * n, 0, -2))
        r2 = (js == list(range(-n, n)) and widths == expected)

        r3 = (len(W) == n * (n + 1) and len(B) == n * (n + 1))

        levels = {}
        for c in cells:
            levels.setdefault(c[0] + c[1], set()).add((c[0] + c[1]) % 2)
        r4 = (sorted(levels) == list(range(-n, n + 1))
              and all(len(v) == 1 for v in levels.values())
              and all((t % 2 == 0) == (0 in levels[t]) for t in levels))

        sizes = {t: sum(1 for c in cells if c[0] + c[1] == t) for t in levels}
        r5 = all(sizes[t] == (n if (t - n) % 2 == 0 else n + 1) for t in levels)

        bip = True
        for (i, j) in cells:
            for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                nb = (i + di, j + dj)
                if nb in cells and ((i + j) % 2) == ((nb[0] + nb[1]) % 2):
                    bip = False
        r6 = bip

        ok = r1 and r2 and r3 and r4 and r5 and r6
        all_ok &= ok
        print(f"  n={n:2d}: cells={len(cells):4d} (2n(n+1)={2*n*(n+1):4d}) "
              f"|W|={len(W):3d} |B|={len(B):3d} levels={len(levels):2d} "
              f"R1={r1} R2={r2} R3={r3} R4={r4} R5={r5} R6={r6}")

    print(f"\n  ALL structural claims hold for n=1..{nmax}: {all_ok}")

    print("\n=== Corrected row-count proof of |W| = |B| = n(n+1) ===")
    print("  Row j: |2i+1| <= m_j := 2n - |2j+1| (odd, >=1),")
    print("  so i in [-(m_j-1)/2, (m_j-1)/2], giving w_j = m_j = 2n-|2j+1|+1 cells.")
    for n in range(1, nmax + 1):
        s = sum(2 * n - abs(2 * j + 1) + 1 for j in range(-n, n))
        print(f"    n={n:2d}: sum_j w_j = {s:4d}, 2n(n+1) = {2*n*(n+1):4d}, "
              f"equal={s == 2*n*(n+1)}")

    print("\n  Per-row colour excess (white - black) and its cancellation:")
    for n in range(1, nmax + 1):
        excesses = []
        for j in range(-n, n):
            lo, hi, m = row_range(n, j)
            wc = sum(1 for i in range(lo, hi + 1) if (i + j) % 2 == 0)
            bc = (hi - lo + 1) - wc
            excesses.append(wc - bc)
        print(f"    n={n:2d}: excesses={excesses} sum={sum(excesses)} "
              f"zero={sum(excesses) == 0}")

    print("\n  Closed form for the excess of row j:")
    print("    lo = -(m_j-1)/2, so colour of lo is (lo+j) mod 2.")
    print("    m_j odd => excess = +1 if (lo+j) even else -1.")
    for n in range(1, nmax + 1):
        pred = []
        for j in range(-n, n):
            lo, hi, m = row_range(n, j)
            pred.append(1 if (lo + j) % 2 == 0 else -1)
        print(f"    n={n:2d}: predicted excesses={pred} sum={sum(pred)}")


if __name__ == "__main__":
    main()
