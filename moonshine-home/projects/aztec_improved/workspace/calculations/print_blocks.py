"""
Print the ACTUAL block matrices of K_n in the t-grading, verbatim,
so the block families can be read off the data instead of guessed.

Also print, for each block, its shape and whether it equals
  A_k = k x (k+1), A[r][r]=-1, A[r][r+1]=+1
  C_k = (k+1) x k, C[r][r]=+1, C[r+1][r]=+1
  A_k^T, C_k^T
"""

import sys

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

def transpose(M):
    return [list(r) for r in zip(*M)]

def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    for n in range(1, nmax + 1):
        lv, bl = blocks(n)
        ts = sorted(lv)
        print(f"\n########## n = {n} ##########")
        print("level sizes:", [(t, len(lv[t])) for t in ts])
        for t in ts[:-1]:
            M = bl[t]
            r, c = len(M), len(M[0])
            k = min(r, c)
            tag = []
            if r == k and c == k + 1:
                if M == A_k(k): tag.append("A_k")
                if M == transpose(C_k(k)): tag.append("C_k^T")
            if r == k + 1 and c == k:
                if M == C_k(k): tag.append("C_k")
                if M == transpose(A_k(k)): tag.append("A_k^T")
            print(f"  t={t:+d}  shape {r}x{c}  -> {tag if tag else 'UNKNOWN'}")
            for row in M:
                print("      ", row)

if __name__ == "__main__":
    main()
