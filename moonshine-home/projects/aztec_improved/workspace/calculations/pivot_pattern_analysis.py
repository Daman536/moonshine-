"""
Analyze the ACTUAL pivot pattern of the natural level ordering.

Key observation from natural_order_pivots.py: the pivots come in two regimes.
For n=6 the sequence is
  1 x21, -2, -3, -11/3, -45/11, -197/45, -903/197, -1412/903, -772/353,
  -2007/772, -5506/2007, -13777/5506, -18368/13777, -487/287, -7321/3896,
  -12753/7321, -5024/4251, -212/157, -565/424, -608/565, -21/19, -64/63

The first n(n+1)/2 = 21 pivots are all +1 (n even) or -1 (n odd).
The remaining n(n+1)/2 pivots are the "hard" ones.

This script tests the hypothesis:
  H: the first n(n+1)/2 pivots are all +-1, and the last n(n+1)/2 pivots
     have product +-2^{n(n+1)/2}.
If H holds, then det B_n = (+-1)^{n(n+1)/2} * prod(hard pivots), and the
whole determinant is carried by the hard half.

We also test the stronger structural hypothesis:
  H2: the hard pivots, read in order, are the ratios of a sequence
      q_0, q_1, ..., q_{m} with q_0 = 1 and q_m = 2^{n(n+1)/2},
      i.e. hard pivot k = q_k / q_{k-1}.
"""
import sys
from fractions import Fraction

sys.path.insert(0, "workspace/calculations")


def build_B(n):
    """Signed biadjacency matrix of AZ(n).

    Cells (i,j) with |2i+1|+|2j+1| <= 2n, i.e. |i+0.5|+|j+0.5| <= n.
    White = i+j even, black = i+j odd.
    Horizontal edge (same j, i and i+1): sign +1 if lower endpoint i+j even else -1.
    Vertical edge (same i, j and j+1): sign +1.
    """
    cells = []
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n:
                cells.append((i, j))
    white = [c for c in cells if (c[0] + c[1]) % 2 == 0]
    black = [c for c in cells if (c[0] + c[1]) % 2 == 1]
    widx = {c: k for k, c in enumerate(white)}
    bidx = {c: k for k, c in enumerate(black)}
    B = [[0] * len(black) for _ in range(len(white))]
    for (i, j) in white:
        # horizontal neighbour (i+1, j) or (i-1, j)
        for di in (+1, -1):
            nb = (i + di, j)
            if nb in bidx:
                lower = min(i, i + di)
                s = 1 if (lower + j) % 2 == 0 else -1
                B[widx[(i, j)]][bidx[nb]] = s
        # vertical neighbour (i, j+1) or (i, j-1)
        for dj in (+1, -1):
            nb = (i, j + dj)
            if nb in bidx:
                B[widx[(i, j)]][bidx[nb]] = 1
    return B, white, black


def natural_order(B, white, black):
    """Rows sorted by level t=i+j then i; cols likewise."""
    rp = sorted(range(len(white)), key=lambda k: (white[k][0] + white[k][1], white[k][0]))
    cp = sorted(range(len(black)), key=lambda k: (black[k][0] + black[k][1], black[k][0]))
    M = [[Fraction(B[r][c]) for c in cp] for r in rp]
    return M, [white[k] for k in rp], [black[k] for k in cp]


def eliminate(M):
    """Plain Gaussian elimination, no pivoting. Returns pivots or None."""
    n = len(M)
    A = [row[:] for row in M]
    piv = []
    for k in range(n):
        p = A[k][k]
        if p == 0:
            return None, piv
        piv.append(p)
        for i in range(k + 1, n):
            if A[i][k] != 0:
                f = A[i][k] / p
                for j in range(k, n):
                    A[i][j] -= f * A[k][j]
    return piv, piv


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("Pivot pattern analysis: first-half vs second-half structure")
    print("=" * 78)
    for n in range(1, nmax + 1):
        B, white, black = build_B(n)
        M, wr, bc = natural_order(B, white, black)
        piv, _ = eliminate(M)
        m = n * (n + 1) // 2
        size = len(M)
        print(f"\n--- n = {n}  (size {size}, m = n(n+1)/2 = {m}) ---")
        if piv is None:
            print("  ELIMINATION FAILED (zero pivot)")
            continue
        first = piv[:m]
        second = piv[m:]
        first_units = all(abs(p) == 1 for p in first)
        prod_first = Fraction(1)
        for p in first:
            prod_first *= p
        prod_second = Fraction(1)
        for p in second:
            prod_second *= p
        print(f"  first {m} pivots all +-1: {first_units}")
        print(f"  prod(first) = {prod_first}")
        print(f"  prod(second) = {prod_second}")
        print(f"  |prod(second)| = {abs(prod_second)}   2^m = {2**m}   match={abs(prod_second) == 2**m}")
        # H2: are the second-half pivots ratios of a monotone sequence?
        q = [Fraction(1)]
        for p in second:
            q.append(q[-1] * p)
        print(f"  q sequence (cumulative products of second half):")
        print(f"    {[str(x) for x in q]}")
        # check q_k = 2^k * something?
        print(f"  q_k / 2^k: {[str(q[k] / (2**k)) for k in range(len(q))]}")


if __name__ == "__main__":
    main()
