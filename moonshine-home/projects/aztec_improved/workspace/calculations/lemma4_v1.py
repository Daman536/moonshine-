"""
Lemma 4 v1: (u,v)-coordinate structure of the signed biadjacency matrix B_n,
level decomposition, block structure, determinant recursion.

Coordinates: for cell (i,j) put u = i+j, v = i-j.  Then
  AZ(n) = {(u,v) : u in [-n-1, n-1], v in [-n, n], u = v mod 2}
  colour = parity of u  (u even = WHITE = row of B_n, u odd = BLACK = column)
  neighbours of (u,v) are (u+1, v+1) and (u+1, v-1).

Sign rule (as in schur_correct.py): vertical (i-direction) edges +1;
horizontal (j-direction) edges -1 iff the lower-j endpoint is white (u even).

Output is also written to workspace/calculations/out_lemma4_v1.txt
"""
import sys
from fractions import Fraction

OUT = []


def p(*a):
    s = " ".join(str(x) for x in a)
    OUT.append(s)
    print(s)


def cells(n):
    return [(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


def uv(c):
    i, j = c
    return (i + j, i - j)


def build(n):
    cs = cells(n)
    white = sorted([c for c in cs if (c[0] + c[1]) % 2 == 0], key=uv)
    black = sorted([c for c in cs if (c[0] + c[1]) % 2 == 1], key=uv)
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


def det(M):
    n = len(M)
    if n == 0:
        return 1
    A = [[Fraction(x) for x in row] for row in M]
    sign = 1
    prev = Fraction(1)
    for k in range(n - 1):
        if A[k][k] == 0:
            piv = None
            for r in range(k + 1, n):
                if A[r][k] != 0:
                    piv = r
                    break
            if piv is None:
                return 0
            A[k], A[piv] = A[piv], A[k]
            sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                A[i][j] = (A[i][j] * A[k][k] - A[i][k] * A[k][j]) / prev
        prev = A[k][k]
        for i in range(k + 1, n):
            A[i][k] = 0
    val = sign * A[n - 1][n - 1]
    assert val.denominator == 1
    return int(val)


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    p("=== Lemma 4 v1: (u,v) structure of signed B_n ===")
    dets = {0: 1}
    for n in range(1, nmax + 1):
        B, W, Bl = build(n)
        dets[n] = det(B)

    p("")
    p(" n |  |W| |  |B| |            det B_n | 2^(n(n+1)/2) | ratio | eps=ratio/2^n")
    for n in range(1, nmax + 1):
        B, W, Bl = build(n)
        r = Fraction(dets[n], dets[n - 1])
        eps = r / 2 ** n
        p(f"{n:2d} | {len(W):4d} | {len(Bl):4d} | {dets[n]:>19d} | {2**(n*(n+1)//2):>12d} | {str(r):>6s} | {eps}")

    p("")
    p("check  det B_n == (-1)^n 2^n det B_{n-1}  for n=1..%d :" % nmax,
      all(Fraction(dets[n], dets[n - 1]) == (-1) ** n * 2 ** n for n in range(1, nmax + 1)))
    p("check  |det B_n| == 2^(n(n+1)/2)          for n=1..%d :" % nmax,
      all(abs(dets[n]) == 2 ** (n * (n + 1) // 2) for n in range(1, nmax + 1)))

    p("")
    p("=== level structure: u -> (#rows, #cols) ===")
    for n in range(1, min(nmax, 5) + 1):
        B, W, Bl = build(n)
        lv = {}
        for c in W:
            lv.setdefault(uv(c)[0], [0, 0])[0] += 1
        for c in Bl:
            lv.setdefault(uv(c)[0], [0, 0])[1] += 1
        p(f"n={n}: ", [(u, lv[u][0], lv[u][1]) for u in sorted(lv)])

    p("")
    p("=== nonzero blocks (n=2,3) ===")
    for n in [2, 3]:
        B, W, Bl = build(n)
        ridx, cidx = {}, {}
        for k, c in enumerate(W):
            ridx.setdefault(uv(c)[0], []).append(k)
        for k, c in enumerate(Bl):
            cidx.setdefault(uv(c)[0], []).append(k)
        p(f"--- n={n}: row levels {sorted(ridx)}, col levels {sorted(cidx)}")
        for a in sorted(ridx):
            for b in sorted(cidx):
                blk = [[B[i][j] for j in cidx[b]] for i in ridx[a]]
                if any(any(x != 0 for x in row) for row in blk):
                    p(f"  block (row u={a}, col u'={b}) shape {len(blk)}x{len(blk[0])}:")
                    for row in blk:
                        p("      ", row)

    with open("workspace/calculations/out_lemma4_v1.txt", "w") as f:
        f.write("\n".join(OUT) + "\n")


if __name__ == "__main__":
    main()
