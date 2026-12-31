"""Route R1: Kasteleyn matrix for AZ(n), exact integer determinant.

The dual graph of AZ(n) is planar bipartite: black = cells with (i+j) even,
white = cells with (i+j) odd.  Every domino joins a black to a white cell.

Kasteleyn's theorem: for a planar bipartite graph, the number of perfect
matchings equals |det K| where K is the biadjacency matrix with entries
K[b,w] = 1 if b~w, multiplied by a Kasteleyn signing (a signing such that the
product of signs around every face of length 0 mod 4 is -1).

For the Aztec diamond, a valid Kasteleyn signing is:
   K[b,w] = +1 if the edge is "vertical" (w is directly above b), else
   K[b,w] = +i ... but we want integers.

Simplest integer Kasteleyn signing for the square lattice: orient edges so that
each face has an odd number of clockwise-oriented edges.  A standard choice:
   horizontal edge (b,w) with w to the right of b:  +1
   vertical edge (b,w) with w above b:              +1 if b is black... 

We use the well-known Pfaffian/Kasteleyn signing:
   K[b,w] = 1 for all edges, then multiply by (-1) on vertical edges whose
   lower cell is white.  This gives a valid Kasteleyn signing for the square
   lattice (each unit face has exactly one sign-flipped edge).

We compute det K exactly with integer arithmetic (fraction-free Bareiss) and
compare |det K| with the known counts.
"""
import sys
from fractions import Fraction

def cells_of(n):
    out = set()
    for i in range(-n, n):
        for j in range(-n, n):
            if abs(2*i+1) + abs(2*j+1) <= 2*n:
                out.add((i, j))
    return out

def kasteleyn_matrix(n):
    cells = cells_of(n)
    black = sorted(c for c in cells if (c[0]+c[1]) % 2 == 0)
    white = sorted(c for c in cells if (c[0]+c[1]) % 2 == 1)
    assert len(black) == len(white), (len(black), len(white))
    widx = {w: k for k, w in enumerate(white)}
    m = len(black)
    K = [[0]*m for _ in range(m)]
    for r, b in enumerate(black):
        i, j = b
        for nb in ((i+1, j), (i-1, j), (i, j+1), (i, j-1)):
            if nb in cells:
                s = 1
                # Kasteleyn signing: flip sign on vertical edges whose lower
                # cell is white.
                if nb[0] == i:  # vertical edge
                    lower = b if j < nb[1] else nb
                    if (lower[0]+lower[1]) % 2 == 1:
                        s = -1
                K[r][widx[nb]] = s
    return K

def det_bareiss(M):
    """Exact integer determinant via fraction-free Bareiss."""
    A = [row[:] for row in M]
    n = len(A)
    if n == 0:
        return 1
    sign = 1
    prev = 1
    for k in range(n-1):
        if A[k][k] == 0:
            piv = None
            for r in range(k+1, n):
                if A[r][k] != 0:
                    piv = r
                    break
            if piv is None:
                return 0
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        for i in range(k+1, n):
            for j in range(k+1, n):
                A[i][j] = (A[i][j]*A[k][k] - A[i][k]*A[k][j]) // prev
        prev = A[k][k]
        for i in range(k+1, n):
            A[i][k] = 0
    return sign * A[n-1][n-1]

def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("n | |det K| | 2^{n(n+1)/2} | match")
    for n in range(1, nmax+1):
        K = kasteleyn_matrix(n)
        d = abs(det_bareiss(K))
        f = 2**(n*(n+1)//2)
        print("%2d | %20d | %20d | %s" % (n, d, f, d == f))

if __name__ == "__main__":
    main()
