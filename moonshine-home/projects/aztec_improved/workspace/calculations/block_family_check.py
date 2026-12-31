"""
Check the block families of the signed biadjacency B_n in the t-grading,
for n = 1..8, and identify EVERY block against the candidate families:

  A_k : k x (k+1),  A[r][r] = -1, A[r][r+1] = +1
  C_k : (k+1) x k,  C[r][r] = +1, C[r+1][r] = +1
  D_k : (k+1) x k,  D[r][r] = +1, D[r+1][r] = -1
  and transposes.

Also report the level sizes and the block shapes, so the pattern
(which family at which level, for which parity of n) is read off data.

Additionally: verify that the block-tridiagonal matrix built from the
level grading reproduces B_n EXACTLY (entrywise), which is the real
structural claim.  The earlier assemble_blocks() in block_det_recursion.py
built a (2n+1)-level square matrix from 2n blocks and got det 0; here we
build the actual rectangular |W| x |B| matrix and compare to B_n.
"""

import sys


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def signed_biadjacency(n):
    cells = cells_of(n)
    white = sorted([c for c in cells if (c[0] + c[1]) % 2 == 0],
                   key=lambda c: (c[0] + c[1], c[0]))
    black = sorted([c for c in cells if (c[0] + c[1]) % 2 == 1],
                   key=lambda c: (c[0] + c[1], c[0]))
    widx = {c: k for k, c in enumerate(white)}
    bidx = {c: k for k, c in enumerate(black)}
    B = [[0] * len(black) for _ in white]
    for (i, j) in white:
        for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            nb = (i + di, j + dj)
            if nb in bidx:
                s = 1
                if di == 0:
                    lower = (i, j) if j < nb[1] else nb
                    if (lower[0] + lower[1]) % 2 == 0:
                        s = -1
                B[widx[(i, j)]][bidx[nb]] = s
    return B, white, black


def A_k(k):
    return [[(-1 if c == r else (1 if c == r + 1 else 0)) for c in range(k + 1)]
            for r in range(k)]


def C_k(k):
    return [[(1 if (c == r or c == r - 1) else 0) for c in range(k)]
            for r in range(k + 1)]


def D_k(k):
    return [[(1 if c == r else (-1 if c == r - 1 else 0)) for c in range(k)]
            for r in range(k + 1)]


def transpose(M):
    return [list(r) for r in zip(*M)]


def identify(M):
    r, c = len(M), len(M[0])
    k = min(r, c)
    names = []
    if r == k and c == k + 1:
        if M == A_k(k):
            names.append(f"A_{k}")
        if M == transpose(C_k(k)):
            names.append(f"C_{k}^T")
        if M == transpose(D_k(k)):
            names.append(f"D_{k}^T")
    if r == k + 1 and c == k:
        if M == C_k(k):
            names.append(f"C_{k}")
        if M == D_k(k):
            names.append(f"D_{k}")
        if M == transpose(A_k(k)):
            names.append(f"A_{k}^T")
    return names if names else ["UNKNOWN"]


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    for n in range(1, nmax + 1):
        B, white, black = signed_biadjacency(n)
        rlev, clev = {}, {}
        for k, c in enumerate(white):
            rlev.setdefault(c[0] + c[1], []).append(k)
        for k, c in enumerate(black):
            clev.setdefault(c[0] + c[1], []).append(k)
        rt, ct = sorted(rlev), sorted(clev)
        print(f"\n########## n = {n} ##########")
        print(f"  row levels (white): {[(t, len(rlev[t])) for t in rt]}")
        print(f"  col levels (black): {[(t, len(clev[t])) for t in ct]}")
        # every nonzero block, identified
        for t in rt:
            for s in ct:
                sub = [[B[i][j] for j in clev[s]] for i in rlev[t]]
                if any(any(row) for row in sub):
                    print(f"  block (row t={t:+d}, col s={s:+d}) "
                          f"shape {len(sub)}x{len(sub[0])} -> {identify(sub)}")
        # verify block-tridiagonal reconstruction is exact
        recon = [[0] * len(black) for _ in white]
        for t in rt:
            for s in ct:
                if abs(t - s) <= 1:
                    for a, i in enumerate(rlev[t]):
                        for b, j in enumerate(clev[s]):
                            recon[i][j] = B[i][j]
        print(f"  block-tridiagonal (|t-s|<=1) reconstruction == B_n: {recon == B}")


if __name__ == "__main__":
    main()
