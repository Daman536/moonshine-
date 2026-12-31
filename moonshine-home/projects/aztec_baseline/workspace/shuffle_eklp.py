"""Implement the EKLP destruction + slide and test it.

Setup (cell-center frame): cell (i,j) = [i,i+1]x[j,j+1], center (i+1/2,j+1/2).
AZ(n) = {(i,j) : |2i+1|+|2j+1| <= 2n}.

EKLP coloring: color cell (i,j) by parity of (i+j).  Under this coloring every
domino is bichromatic, so that is NOT the EKLP coloring.

The EKLP coloring that works: color by parity of i (the column).  Then
  - horizontal domino H(i,j) = {(i,j),(i+1,j)} covers columns i, i+1 -> GOOD
  - vertical domino   V(i,j) = {(i,j),(i,j+1)} covers column i twice -> BAD
So bad = vertical.  But vertical dominoes are plentiful in the interior, so
that is also not the EKLP notion.

=> The EKLP notion is genuinely different.  Let's DISCOVER it.

Observation from shuffle_search.py: the dominoes that appear in removable
subsets with high multiplicity (12) are exactly the four "corner" dominoes
  ((-2,-1),(-2,0))  left column, rows -1,0
  ((-1,-2),(0,-2))  bottom row, cols -1,0
  ((-1,1),(0,1))    top row, cols -1,0
  ((1,-1),(1,0))    right column, rows -1,0
These are the four dominoes adjacent to the four "tips" of the diamond.

Let's test the hypothesis: the EKLP slide is a LOCAL ROTATION.  Specifically,
for a tiling of AZ(n), define the "bad" dominoes to be those covering two
cells of the same color under the coloring by parity of (i+j) -- none.  So
instead let's directly implement the standard EKLP algorithm as described in
Propp's survey and check it.

Standard EKLP algorithm (destruction + sliding), in the diamond orientation:
  - Remove all "bad" dominoes.  A domino is bad if it covers two cells of the
    same color, where cells are colored in the checkerboard pattern.
  - Then slide each remaining domino one unit in a direction determined by its
    type: dominoes of type "north" move NE, "south" move SW, etc.

Since in the square frame every domino is bichromatic, the EKLP algorithm must
be phrased in the DIAMOND frame.  In the diamond frame the cells of AZ(n) are
the unit squares of a lattice rotated 45 degrees, and the checkerboard coloring
of THAT lattice is the coloring by parity of i+j in the square frame... which
makes every domino bichromatic again.

CONCLUSION: the "bad domino" notion in EKLP is defined with respect to a
coloring in which the four corner cells of the diamond all receive the SAME
color.  In the square frame with rows j = -n..n-1 and row j = columns
[-a_j, a_j-1], the four corner cells are:
   top row j=n-1:    (-1, n-1) and (0, n-1)
   bottom row j=-n:  (-1, -n)  and (0, -n)
Coloring by parity of j gives: top row parity (n-1), bottom row parity (-n).
These are equal iff n-1 = -n mod 2 iff 2n-1 = 0 mod 2, false.  So parity of j
does NOT give the four corners the same color.

Coloring by parity of i: corners have i = -1 and i = 0, different parities.
So no 2-coloring of the square frame gives all four corners the same color.

=> The EKLP coloring is on the DIAMOND frame where the four corners are the
four extreme cells, and the coloring is the checkerboard of the diamond frame,
which in the square frame is the coloring by parity of i+j.  Under that
coloring the four corner cells are:
   (-1,n-1): parity n-2 ;  (0,n-1): parity n-1 ;  (-1,-n): parity -n-1 ; (0,-n): parity -n
Not all equal either.

So: I will stop trying to recall and instead DERIVE the correct structure from
the data.  The decisive question is: what is the correct "slide" map?

Let me test the following concrete candidate, which is the actual EKLP rule
expressed in the square frame:

  For a tiling T of AZ(n), a domino is BAD if it is a horizontal domino
  occupying the two cells of a row that are NOT present in the row above
  (i.e. it sticks out at a staircase step).  Equivalently: bad dominoes are
  the horizontal dominoes at the extreme ends of rows.

Let's just enumerate and see which horizontal dominoes occur at row ends.
"""
import sys
from itertools import combinations

def cells_of(n):
    out = set()
    for i in range(-n, n):
        for j in range(-n, n):
            if abs(2*i+1) + abs(2*j+1) <= 2*n:
                out.add((i, j))
    return out

def row_range(n, j):
    a = (2*n + 1 - abs(2*j+1)) // 2
    return (-a, a-1)

def tilings(n):
    cells = cells_of(n)
    order = sorted(cells)
    res = []
    def rec(covered, doms):
        cur = None
        for c in order:
            if c not in covered:
                cur = c
                break
        if cur is None:
            res.append(frozenset(doms))
            return
        i, j = cur
        for nb in ((i+1, j), (i, j+1)):
            if nb in cells and nb not in covered:
                rec(covered | {cur, nb}, doms + [frozenset((cur, nb))])
    rec(frozenset(), [])
    return res

def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    print("n =", n)
    for j in range(n-1, -n-1, -1):
        print("  row j=%3d : columns %s" % (j, row_range(n, j)))
    print()
    T = tilings(n)
    print("|T| =", len(T))
    # For each tiling, list horizontal dominoes and mark which are at row ends
    from collections import Counter
    endcount = Counter()
    interiorcount = Counter()
    for t in T:
        for d in t:
            a, b = sorted(d)
            if a[1] == b[1]:  # horizontal
                j = a[1]
                lo, hi = row_range(n, j)
                at_end = (a[0] == lo) or (b[0] == hi)
                if at_end:
                    endcount[(a, b)] += 1
                else:
                    interiorcount[(a, b)] += 1
    print("horizontal dominoes at row ends (count over all tilings):")
    for d, c in sorted(endcount.items()):
        print("   ", d, c)
    print("horizontal dominoes strictly interior (count):")
    for d, c in sorted(interiorcount.items()):
        print("   ", d, c)

if __name__ == "__main__":
    main()
