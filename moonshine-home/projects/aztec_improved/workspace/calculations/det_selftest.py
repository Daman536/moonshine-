"""
Self-test for det_bareiss against matrices with known determinants.

Purpose: the ordering diagnostic (diagnose_ordering.py) showed two matrices that
are identical up to a row/column permutation producing different |det| values.
That is impossible for a correct determinant routine, so det_bareiss must be
validated before any Kasteleyn-based evidence is trusted.

Tests:
  T1  identity matrices, all sizes 1..8
  T2  upper/lower triangular with prescribed diagonal
  T3  permutation matrices (det = +-1)
  T4  small random integer matrices, compared against exact fraction-free
      Gaussian elimination over Fraction (independent implementation)
  T5  matrices with a zero leading pivot requiring a row swap
"""

import random
from fractions import Fraction
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from count_tilings_fast import det_bareiss


def det_fraction(M):
    """Independent reference: Gaussian elimination over Fraction."""
    A = [[Fraction(x) for x in row] for row in M]
    n = len(A)
    if n == 0:
        return Fraction(1)
    det = Fraction(1)
    for k in range(n):
        piv = None
        for r in range(k, n):
            if A[r][k] != 0:
                piv = r
                break
        if piv is None:
            return Fraction(0)
        if piv != k:
            A[k], A[piv] = A[piv], A[k]
            det = -det
        det *= A[k][k]
        inv = Fraction(1) / A[k][k]
        for i in range(k + 1, n):
            f = A[i][k] * inv
            if f != 0:
                for j in range(k, n):
                    A[i][j] -= f * A[k][j]
    return det


def check(name, M, expected=None):
    got = det_bareiss(M)
    ref = det_fraction(M)
    ok_ref = (got == ref)
    ok_exp = True if expected is None else (got == expected)
    status = "OK " if (ok_ref and ok_exp) else "FAIL"
    print(f"{status} {name:38s} bareiss={got:>10}  fraction={str(ref):>10}"
          + ("" if expected is None else f"  expected={expected:>10}"))
    return ok_ref and ok_exp


def main():
    random.seed(20260115)
    allok = True

    print("=== T1 identity ===")
    for n in range(1, 9):
        M = [[1 if i == j else 0 for j in range(n)] for i in range(n)]
        allok &= check(f"identity {n}x{n}", M, 1)

    print("\n=== T2 triangular ===")
    for n in range(1, 7):
        M = [[0] * n for _ in range(n)]
        d = 1
        for i in range(n):
            for j in range(i, n):
                M[i][j] = random.randint(-3, 3)
            M[i][i] = random.choice([-2, -1, 1, 2, 3])
            d *= M[i][i]
        allok &= check(f"upper triangular {n}x{n}", M, d)

    print("\n=== T3 permutation matrices ===")
    for n in range(2, 7):
        for trial in range(3):
            perm = list(range(n))
            random.shuffle(perm)
            M = [[1 if perm[i] == j else 0 for j in range(n)] for i in range(n)]
            # sign of permutation
            seen = [False] * n
            sign = 1
            for i in range(n):
                if seen[i]:
                    continue
                L = 0
                j = i
                while not seen[j]:
                    seen[j] = True
                    j = perm[j]
                    L += 1
                if L % 2 == 0:
                    sign = -sign
            allok &= check(f"permutation n={n} trial={trial}", M, sign)

    print("\n=== T4 random integer matrices ===")
    for n in range(1, 7):
        for trial in range(4):
            M = [[random.randint(-4, 4) for _ in range(n)] for _ in range(n)]
            allok &= check(f"random n={n} trial={trial}", M)

    print("\n=== T5 zero leading pivot (row swap required) ===")
    cases = [
        ("[[0,1],[1,0]]", [[0, 1], [1, 0]], -1),
        ("[[0,2],[3,4]]", [[0, 2], [3, 4]], -6),
        ("[[0,1,2],[3,4,5],[6,7,8]]", [[0, 1, 2], [3, 4, 5], [6, 7, 8]], 0),
        ("[[0,0,1],[0,2,0],[3,0,0]]", [[0, 0, 1], [0, 2, 0], [3, 0, 0]], -6),
    ]
    for name, M, exp in cases:
        allok &= check(name, M, exp)

    print()
    print(f"ALL SELF-TESTS PASS: {allok}")
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())
