"""Leading principal minors of the Kasteleyn matrix K_n, computed DIRECTLY.

Correction of an error in the first version of this script: the raw Bareiss
diagonal entries A^(k)_{kk} are NOT the ratios M_{k+1}/M_k of leading
principal minors once the fraction-free `prev` division has accumulated, so
the product of raw pivots is not a leading principal minor.  Here every
leading principal minor is computed as an exact integer determinant of the
leading k x k submatrix, using Bareiss on that submatrix alone.

Candidate lemma under test: with black rows and white columns both ordered by
(t, d) = (i+j+1, i-j), the leading 2n x 2n principal minor M_{2n} of K_n
satisfies |M_{2n}| = 2^n.

Also reported: the full |M_k| sequence for small n (looking for a closed
form), and the sanity check |M_N| = |det K_n| = 2^{n(n+1)/2} where N = n(n+1)
is the order of K_n.
"""
import sys

from kasteleyn_check import cells_of, det_bareiss


def key_t(cell):
    i, j = cell
    return (i + j + 1, i - j)


def kasteleyn_matrix_ordered(n, key):
    cells = cells_of(n)
    black = sorted([c for c in cells if (c[0] + c[1]) % 2 == 0], key=key)
    white = sorted([c for c in cells if (c[0] + c[1]) % 2 == 1], key=key)
    assert len(black) == len(white), (len(black), len(white))
    widx = {w: k for k, w in enumerate(white)}
    m = len(black)
    K = [[0] * m for _ in range(m)]
    for r, b in enumerate(black):
        i, j = b
        for nb in ((i + 1, j), (i - 1, j), (i, j + 1), (i, j - 1)):
            if nb in cells:
                s = 1
                if nb[0] == i:  # vertical edge
                    lower = b if j < nb[1] else nb
                    if (lower[0] + lower[1]) % 2 == 1:
                        s = -1
                K[r][widx[nb]] = s
    return K


def leading_minors_direct(K):
    """M_k = det of the leading k x k submatrix, exactly, for k = 0..N."""
    N = len(K)
    out = [1]
    for k in range(1, N + 1):
        sub = [row[:k] for row in K[:k]]
        out.append(det_bareiss(sub))
    return out


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 7
    print("=== candidate lemma: |M_{2n}| = 2^n, t-ordering, DIRECT minors ===")
    print(" n |  N | |M_{2n}| | 2^n | match")
    ok_all = True
    for n in range(1, nmax + 1):
        K = kasteleyn_matrix_ordered(n, key_t)
        N = len(K)
        M = leading_minors_direct(K)
        m2n = abs(M[2 * n])
        target = 2 ** n
        ok = (m2n == target)
        ok_all = ok_all and ok
        print("%2d | %2d | %8d | %4d | %s" % (n, N, m2n, target, ok))
    print("ALL MATCH:", ok_all)

    print()
    print("=== sanity: |M_N| = |det K_n| = 2^{n(n+1)/2} ===")
    for n in range(1, nmax + 1):
        K = kasteleyn_matrix_ordered(n, key_t)
        M = leading_minors_direct(K)
        target = 2 ** (n * (n + 1) // 2)
        print("n=%2d  |M_N|=%d  target=%d  ok=%s"
              % (n, abs(M[-1]), target, abs(M[-1]) == target))

    print()
    print("=== full |M_k| sequence, t-ordering (small n) ===")
    for n in range(1, min(nmax, 4) + 1):
        K = kasteleyn_matrix_ordered(n, key_t)
        M = leading_minors_direct(K)
        print("n=%d  N=%d" % (n, len(K)))
        print("   |M_k| =", [abs(x) for x in M])


if __name__ == "__main__":
    main()
