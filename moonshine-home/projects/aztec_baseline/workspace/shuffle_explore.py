"""Decisive experiment: pin down the EKLP 'bad domino' notion and the slide rule.

Cell (i,j) = [i,i+1] x [j,j+1], center (i+1/2, j+1/2).
AZ(n) = {(i,j) : |2i+1| + |2j+1| <= 2n}.

We enumerate all tilings of AZ(n) for n = 1,2,3 and look for structure.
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

def tilings(n):
    cells = cells_of(n)
    order = sorted(cells)
    res = []
    def rec(covered, doms):
        # find lexicographically smallest uncovered cell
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

def render(n, tiling):
    """ASCII render. rows j from n-1 down to -n, cols i from -n to n-1."""
    # label each domino
    lab = {}
    for k, d in enumerate(sorted(tiling, key=lambda d: sorted(d))):
        for c in d:
            lab[c] = k
    lines = []
    for j in range(n-1, -n-1, -1):
        row = []
        for i in range(-n, n):
            if (i, j) in lab:
                row.append("%2d" % lab[(i, j)])
            else:
                row.append(" .")
        lines.append("j=%3d |" % j + "".join(row))
    return "\n".join(lines)

def dominoes_of(tiling):
    return sorted(tiling, key=lambda d: sorted(d))

def classify(tiling):
    """Return (horizontal list, vertical list)."""
    H, V = [], []
    for d in dominoes_of(tiling):
        a, b = sorted(d)
        if a[1] == b[1]:
            H.append((a, b))
        else:
            V.append((a, b))
    return H, V

def main():
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    T = tilings(n)
    print("n =", n, " number of tilings =", len(T))
    print("cells =", len(cells_of(n)))
    print()
    for idx, t in enumerate(T):
        H, V = classify(t)
        print("--- tiling %d : %d dominoes (%d horizontal, %d vertical)" % (idx, len(t), len(H), len(V)))
        print(render(n, t))
        print("  H:", H)
        print("  V:", V)
        print()

if __name__ == "__main__":
    main()
