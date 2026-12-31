"""
Verify the n-independent BLOCK PATTERN of the Kasteleyn matrix, and
derive the determinant recursion.

Observed for n=1,2,3:
  levels t = -n .. n, sizes alternate  n, n+1, n, n+1, ..., n
  block from level t to t+1:
     if t is even (level t has size k, level t+1 has size k+1):
         A_k = k x (k+1),  A_k[r][r] = -1, A_k[r][r+1] = +1, else 0
     if t is odd  (level t has size k+1, level t+1 has size k):
         C_k = (k+1) x k,  C_k[r][r] = +1, C_k[r+1][r] = +1, else 0

Here we verify this for n up to NMAX, and then compute det K_n exactly
and compare with 2^(n(n+1)/2).
"""

import sys

def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}

def levels(n):
    c = cells_of(n)
    d = {}
    for (i, j) in c:
        d.setdefault(i + j, []).append((i, j))
    return {t: sorted(v) for t, v in sorted(d.items())}

def blocks(n):
    lv = levels(n)
    ts = sorted(lv)
    out = {}
    for t in ts[:-1]:
        A = lv[t]; B = lv[t + 1]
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

def verify_pattern(nmax):
    print("=== block-pattern verification ===")
    allok = True
    for n in range(1, nmax + 1):
        lv, bl = blocks(n)
        ts = sorted(lv)
        sizes = [len(lv[t]) for t in ts]
        expect_sizes = [n if (t - ts[0]) % 2 == 0 else n + 1 for t in ts]
        ok_sizes = sizes == expect_sizes
        ok_blocks = True
        detail = []
        for t in ts[:-1]:
            M = bl[t]
            k = min(len(M), len(M[0]))
            if t % 2 == 0:
                ok_blocks &= (M == A_k(k))
                detail.append(f"t={t:+d}:A_{k}")
            else:
                ok_blocks &= (M == C_k(k))
                detail.append(f"t={t:+d}:C_{k}")
        print(f"  n={n}: sizes={sizes} sizes_ok={ok_sizes} blocks_ok={ok_blocks}")
        print(f"        {' '.join(detail)}")
        allok &= ok_sizes and ok_blocks
    print("ALL PATTERN CHECKS PASS:", allok)
    return allok

# ---------------------------------------------------------------- det

def det_bareiss(M):
    """Exact integer determinant via fraction-free Bareiss elimination."""
    n = len(M)
    if n == 0:
        return 1
    A = [row[:] for row in M]
    sign = 1
    prev = 1
    for k in range(n - 1):
        if A[k][k] == 0:
            piv = None
            for r in range(k + 1, n):
                if A[r][k] != 0:
                    piv = r; break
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
    """Full signed bipartite adjacency matrix of AZ(n)."""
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

def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    verify_pattern(nmax)
    print("\n=== det K_n vs 2^(n(n+1)/2) ===")
    print(f"{'n':>3} {'|det K_n|':>22} {'2^(n(n+1)/2)':>22} {'match':>6}")
    for n in range(1, nmax + 1):
        M = full_kasteleyn(n)
        d = abs(det_bareiss(M))
        e = 2 ** (n * (n + 1) // 2)
        print(f"{n:>3} {d:>22} {e:>22} {str(d == e):>6}")

if __name__ == "__main__":
    main()
