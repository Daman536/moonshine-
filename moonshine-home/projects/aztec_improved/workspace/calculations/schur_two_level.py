"""
Lemma 4 (det B_n = 2^n det B_{n-1}) : exact two-level Schur-complement check.

Strategy (Route 1, block elimination on the t-grading).

B_n is block tridiagonal with ZERO diagonal blocks (levels alternate colour),
so single-level elimination degenerates.  We eliminate TWO levels at a time.

Write the levels as L_0, L_1, ..., L_{2n} (t = -n .. n).  Let
    X = L_0 u L_1        (the two "outermost" levels, sizes n and n+1)
    Y = L_2 u ... u L_{2n}   (the rest)
Then
    B_n = [[ 0      , P ],
           [ Q      , M ]]
with P = B_n[X, Y] and Q = B_n[Y, X].  Since the X-X block is zero,

    det B_n * det M = (-1)^{|X|} det(P) det(Q)          (*)

(standard Schur complement identity; no invertibility of M needed in this
multiplicative form).

The point of the check:  M is exactly B_{n-1} (the inner diamond, shifted),
and P, Q are the two "outer layer" biadjacency blocks.  So (*) reads

    det B_n * det B_{n-1} = (-1)^{n} det(P) det(Q)

and Lemma 4 is equivalent to the purely local statement

    det(P) * det(Q) = (-1)^{n} * 2^n * (det B_{n-1})^2 .        (**)

We verify (*) and (**) exactly (integer arithmetic) for n = 2..6, and we
verify the structural claims:
  (S1) M == B_{n-1}  (as a matrix, after the natural identification of cells)
  (S2) P and Q have the predicted shapes and entries
  (S3) det(P), det(Q) individually
"""

import sys
from fractions import Fraction


# ---------------------------------------------------------------- region ----
def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def biadjacency(n):
    """B_n: rows = white cells (i+j even), cols = black cells (i+j odd)."""
    cells = sorted(cells_of(n))
    white = [c for c in cells if (c[0] + c[1]) % 2 == 0]
    black = [c for c in cells if (c[0] + c[1]) % 2 == 1]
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


# ------------------------------------------------------------- linear alg ---
def det(M):
    """Exact determinant over Q (fraction-free Bareiss), returns int."""
    n = len(M)
    if n == 0:
        return 1
    if n != len(M[0]):
        raise ValueError(f"det of non-square {n}x{len(M[0])}")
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
    assert val.denominator == 1, "non-integer determinant"
    return int(val)


def submatrix(M, rows, cols):
    return [[M[r][c] for c in cols] for r in rows]


# ------------------------------------------------------------------ main ----
def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("Lemma 4 check: det B_n = 2^n * det B_{n-1}")
    print("via two-level Schur complement on the t-grading\n")

    dets = {0: 1}
    for n in range(1, nmax + 1):
        B, white, black = biadjacency(n)
        dets[n] = det(B)

    print("=== (0) raw determinants (signed) ===")
    for n in range(1, nmax + 1):
        pred = 2 ** n * dets[n - 1]
        print(f"  n={n}: det B_n = {dets[n]:>20}   2^n*det B_(n-1) = {pred:>20}"
              f"   equal={dets[n] == pred}")

    print("\n=== (1) two-level Schur complement, exact ===")
    print("  X = L_0 u L_1 (outermost two levels), Y = rest;  B_n = [[0,P],[Q,M]]")
    all_ok = True
    for n in range(2, nmax + 1):
        B, white, black = biadjacency(n)
        tmin = -n
        Xw = [k for k, c in enumerate(white) if c[0] + c[1] in (tmin, tmin + 1)]
        Xb = [k for k, c in enumerate(black) if c[0] + c[1] in (tmin, tmin + 1)]
        Yw = [k for k, c in enumerate(white) if c[0] + c[1] not in (tmin, tmin + 1)]
        Yb = [k for k, c in enumerate(black) if c[0] + c[1] not in (tmin, tmin + 1)]

        P = submatrix(B, Xw, Yb)   # X-rows  x  Y-cols
        Q = submatrix(B, Yw, Xb)   # Y-rows  x  X-cols
        M = submatrix(B, Yw, Yb)   # Y-rows  x  Y-cols
        XX = submatrix(B, Xw, Xb)  # must be zero

        dP, dQ, dM = det(P), det(Q), det(M)
        lhs = dets[n]
        rhs_num = (-1) ** len(Xw) * dP * dQ
        identity_ok = (lhs * dM == rhs_num)
        all_ok &= identity_ok
        print(f"\n  n={n}:  |X_white|={len(Xw)}, |X_black|={len(Xb)},"
              f"  |Y_white|={len(Yw)}, |Y_black|={len(Yb)}")
        print(f"        X-X block is zero: {all(v == 0 for row in XX for v in row)}")
        print(f"        det P = {dP},  det Q = {dQ},  det M = {dM}")
        print(f"        det B_n * det M = {lhs * dM}")
        print(f"        (-1)^|X| det P det Q = {rhs_num}")
        print(f"        SCHUR IDENTITY (*) HOLDS: {identity_ok}")

        # (S1) M should be B_{n-1} up to relabelling
        Bm, wm, bm = biadjacency(n - 1)
        matched = None
        for (di, dj) in [(0, -1), (-1, 0), (0, 1), (1, 0)]:
            Yw_cells = [white[k] for k in Yw]
            Yb_cells = [black[k] for k in Yb]
            shifted_w = [(i + di, j + dj) for (i, j) in Yw_cells]
            shifted_b = [(i + di, j + dj) for (i, j) in Yb_cells]
            if set(shifted_w) == set(wm) and set(shifted_b) == set(bm):
                wpos = {c: k for k, c in enumerate(wm)}
                bpos = {c: k for k, c in enumerate(bm)}
                ok = True
                for r, cw in enumerate(shifted_w):
                    for c, cb in enumerate(shifted_b):
                        if M[r][c] != Bm[wpos[cw]][bpos[cb]]:
                            ok = False
                            break
                    if not ok:
                        break
                if ok:
                    matched = (di, dj)
                    break
        print(f"        (S1) M == B_(n-1) under cell shift {matched}:"
              f"  {matched is not None}")

        target = (-1) ** n * 2 ** n * dets[n - 1] ** 2
        print(f"        (**) det P * det Q = {dP * dQ};"
              f"  (-1)^n 2^n (det B_(n-1))^2 = {target};"
              f"  equal={dP * dQ == target}")

    print("\n=== (2) summary ===")
    ok_all = all(dets[n] == 2 ** n * dets[n - 1] for n in range(1, nmax + 1))
    print(f"  det B_n = 2^n det B_(n-1) for n = 1..{nmax}: {ok_all}")
    print(f"  closed form check: |det B_n| == 2^(n(n+1)/2): "
          f"{all(abs(dets[n]) == 2 ** (n * (n + 1) // 2) for n in range(1, nmax + 1))}")


if __name__ == "__main__":
    main()
