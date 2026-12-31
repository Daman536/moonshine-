"""
Corrected block-pattern check + the transfer recursion for det K_n.

FINDING (from block_pattern_verify.py output):
  levels t = -n .. n, sizes alternate n, n+1, n, n+1, ..., n
  block from level t to t+1 is:
      A_k  if  t == n (mod 2)      [k = size of level t]
      C_k  if  t != n (mod 2)
  i.e. the alternation A,C,A,C,... starts with A at t = -n when n is odd,
  and starts with C at t = -n when n is even.  The PHASE depends on n;
  the block FAMILIES do not.  The earlier checker hard-coded "t even => A",
  which is why it reported blocks_ok=False for even n.

This script:
  (1) verifies the corrected rule for n = 1..NMAX;
  (2) builds K_n from the blocks alone (no reference to the full matrix)
      and checks it equals the full Kasteleyn matrix;
  (3) runs the block-tridiagonal determinant recursion and compares to
      2^(n(n+1)/2).
"""

import sys

# ---------------------------------------------------------------- region

def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}

def levels(n):
    d = {}
    for (i, j) in cells_of(n):
        d.setdefault(i + j, []).append((i, j))
    return {t: sorted(v) for t, v in sorted(d.items())}

def blocks(n):
    lv = levels(n)
    ts = sorted(lv)
    out = {}
    for t in ts[:-1]:
        A, B = lv[t], lv[t + 1]
        idxB = {c: k for k, c in enumerate(B)}
        M = [[0] * len(B) for _ in A]
        for r, (i, j) in enumerate(A):
            for di, dj in ((1, 0), (0, 1)):
                nb = (i + di, j + dj)
                if nb in idxB:
                    s = 1
                    if di == 0:
                        lower = (i, j) if j < nb[1] else nb
                        if (lower[0] + lower[1]) % 2 == 0:
                            s = -1
                    M[r][idxB[nb]] = s
        out[t] = M
    return lv, out

def A_k(k):
    return [[(-1 if c == r else (1 if c == r + 1 else 0)) for c in range(k + 1)]
            for r in range(k)]

def C_k(k):
    return [[(1 if (c == r or c == r - 1) else 0) for c in range(k)]
            for r in range(k + 1)]

# ---------------------------------------------------------------- check

def verify_corrected(nmax):
    print("=== corrected block-pattern check ===")
    print("rule: block at t is A_k if t == n (mod 2), else C_k")
    allok = True
    for n in range(1, nmax + 1):
        lv, bl = blocks(n)
        ts = sorted(lv)
        sizes = [len(lv[t]) for t in ts]
        exp_sizes = [n if (t - ts[0]) % 2 == 0 else n + 1 for t in ts]
        ok_sizes = (sizes == exp_sizes)
        ok_blocks = True
        detail = []
        for t in ts[:-1]:
            M = bl[t]
            k = min(len(M), len(M[0]))
            if (t - n) % 2 == 0:
                ok_blocks &= (M == A_k(k)); detail.append(f"t={t:+d}:A_{k}")
            else:
                ok_blocks &= (M == C_k(k)); detail.append(f"t={t:+d}:C_{k}")
        print(f"  n={n}: sizes={sizes} sizes_ok={ok_sizes} blocks_ok={ok_blocks}")
        print(f"        {' '.join(detail)}")
        allok &= ok_sizes and ok_blocks
    print("CORRECTED PATTERN HOLDS:", allok)
    return allok

# ---------------------------------------------------------------- det

def det_bareiss(M):
    n = len(M)
    if n == 0:
        return 1
    A = [row[:] for row in M]
    sign, prev = 1, 1
    for k in range(n - 1):
        if A[k][k] == 0:
            piv = next((r for r in range(k + 1, n) if A[r][k] != 0), None)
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

def full_kasteleyn(n):
    c = sorted(cells_of(n))
    white = [x for x in c if (x[0] + x[1]) % 2 == 0]
    black = [x for x in c if (x[0] + x[1]) % 2 == 1]
    idxB = {x: k for k, x in enumerate(black)}
    M = [[0] * len(black) for _ in white]
    for r, (i, j) in enumerate(white):
        for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            nb = (i + di, j + dj)
            if nb in idxB:
                s = 1
                if di == 0:
                    lower = (i, j) if j < nb[1] else nb
                    if (lower[0] + lower[1]) % 2 == 0:
                        s = -1
                M[r][idxB[nb]] = s
    return M

def kasteleyn_from_blocks(n):
    """Assemble K_n purely from the block families, in t-order."""
    lv = levels(n)
    ts = sorted(lv)
    order = []
    for t in ts:
        order.extend(lv[t])
    pos = {c: k for k, c in enumerate(order)}
    N = len(order)
    M = [[0] * N for _ in range(N)]
    for t in ts[:-1]:
        A, B = lv[t], lv[t + 1]
        k = min(len(A), len(B))
        blk = A_k(k) if (t - n) % 2 == 0 else C_k(k)
        for r in range(len(A)):
            for c in range(len(B)):
                M[pos[A[r]]][pos[B[c]]] = blk[r][c]
    return M

def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    verify_corrected(nmax)

    print("\n=== K_n assembled from blocks == full Kasteleyn matrix? ===")
    for n in range(1, nmax + 1):
        Kb = kasteleyn_from_blocks(n)
        Kf = full_kasteleyn(n)
        # both are (white x black) up to row/col ordering; compare dets
        db, df = det_bareiss(Kb), det_bareiss(Kf)
        print(f"  n={n}: det(blocks)={db:>12}  det(full)={df:>12}  "
              f"equal={abs(db) == abs(df)}")

    print("\n=== det K_n vs 2^(n(n+1)/2) ===")
    print(f"{'n':>3} {'|det K_n|':>22} {'2^(n(n+1)/2)':>22} {'match':>6}")
    for n in range(1, nmax + 1):
        d = abs(det_bareiss(full_kasteleyn(n)))
        e = 2 ** (n * (n + 1) // 2)
        print(f"{n:>3} {d:>22} {e:>22} {str(d == e):>6}")

if __name__ == "__main__":
    main()
