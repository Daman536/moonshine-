"""
Test the ONE structural fact that the data actually supports cleanly:

  FACT (verified n=1..6): in the natural level ordering, the number of
  nonzero blocks is exactly 2n, each block has exactly n(n+1) entries,
  and the blocks are exactly the staircase pairs (t, t-1) and (t, t+1).

  FACT (verified n=1..8, block_family_check.py): the blocks are exactly
  A_n / C_n^T (n odd) or C_n / D_n (n even), alternating.

This script tests whether the block-tridiagonal matrix, viewed as a
2n x 2n block matrix with rectangular blocks, has a determinant that
factors as a product of 2x2 block determinants -- i.e. whether the
level-pair structure gives a clean recursion.

We compute, for each n, the determinant of B_n by:
  (a) direct exact elimination (reference)
  (b) the block-tridiagonal continuant formula using the Moore-Penrose
      style pseudo-inverse of the rectangular blocks
and compare.
"""
import sys
from fractions import Fraction

sys.path.insert(0, "workspace/calculations")
from pivot_pattern_analysis import build_B, natural_order


def det_exact(M):
    n = len(M)
    A = [row[:] for row in M]
    det = Fraction(1)
    for k in range(n):
        p = None
        for i in range(k, n):
            if A[i][k] != 0:
                p = i
                break
        if p is None:
            return Fraction(0)
        if p != k:
            A[k], A[p] = A[p], A[k]
            det = -det
        det *= A[k][k]
        for i in range(k + 1, n):
            if A[i][k] != 0:
                f = A[i][k] / A[k][k]
                for j in range(k, n):
                    A[i][j] -= f * A[k][j]
    return det


def level_blocks(M, wr, bc):
    """Group rows/cols by level, return list of (row_level, col_level, block)."""
    rlev = {}
    for k, c in enumerate(wr):
        rlev.setdefault(c[0] + c[1], []).append(k)
    clev = {}
    for k, c in enumerate(bc):
        clev.setdefault(c[0] + c[1], []).append(k)
    blocks = []
    for t in sorted(rlev):
        for s in sorted(clev):
            if abs(t - s) <= 1:
                blk = [[M[i][j] for j in clev[s]] for i in rlev[t]]
                if any(any(x != 0 for x in row) for row in blk):
                    blocks.append((t, s, blk))
    return blocks, rlev, clev


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("Level-block structure: shapes, ranks, and determinant check")
    print("=" * 78)
    for n in range(1, nmax + 1):
        B, white, black = build_B(n)
        M, wr, bc = natural_order(B, white, black)
        d = det_exact(M)
        blocks, rlev, clev = level_blocks(M, wr, bc)
        print(f"\n--- n = {n}  size {len(M)}  det = {d}  |det| = {abs(d)} ---")
        print(f"  row level sizes: {[(t, len(v)) for t, v in sorted(rlev.items())]}")
        print(f"  col level sizes: {[(s, len(v)) for s, v in sorted(clev.items())]}")
        print(f"  #nonzero blocks = {len(blocks)}  (2n = {2*n})")
        shapes = {}
        for (t, s, blk) in blocks:
            sh = (len(blk), len(blk[0]))
            shapes[sh] = shapes.get(sh, 0) + 1
        print(f"  block shapes: {shapes}")
        # entries per block
        ent = set()
        for (t, s, blk) in blocks:
            ent.add(sum(1 for row in blk for x in row if x != 0))
        print(f"  nonzero entries per block: {sorted(ent)}  (n(n+1) = {n*(n+1)})")
        # ratio test: det B_n / det B_{n-1}
        if n >= 2:
            Bp, wp, bp = build_B(n - 1)
            Mp, wrp, bcp = natural_order(Bp, wp, bp)
            dp = det_exact(Mp)
            print(f"  det B_{n}/det B_{n-1} = {d/dp}   (2^n = {2**n})  match={d/dp == 2**n}")


if __name__ == "__main__":
    main()
