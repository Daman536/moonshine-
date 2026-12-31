"""
Test whether the 'step-wise factorization' claim in Lemma 4' is a real
structural fact or a restatement of the data.

Claim under test: (T_n^n)[0][0] = prod_{k=1}^{n} 2^k.

We test the STRONGER, level-by-level claim that would make the induction work:
define f(k) = number of walks of length k on path 0..k from 0 to 0.
If f(k) = 2^k for all k, then the product telescopes to 2^{n(n+1)/2}.

Also test the alternative: is (T_n^n)[0][0] equal to the number of walks of
length n on the INFINITE path from 0 to 0 (no boundary), which is the central
trinomial coefficient?  If so, the boundary plays no role and the formula
2^{n(n+1)/2} would be a coincidence -- which we must rule out.
"""
import sys
from itertools import product

def T_power_corner(n):
    """(T_n^n)[0][0] by exact integer matrix power."""
    m = n
    T = [[0] * (m + 1) for _ in range(m + 1)]
    for i in range(m + 1):
        T[i][i] = 1
        if i + 1 <= m:
            T[i][i + 1] = 1
        if i - 1 >= 0:
            T[i][i - 1] = 1
    # matrix power
    def mul(A, B):
        s = len(A)
        C = [[0] * s for _ in range(s)]
        for i in range(s):
            Ai = A[i]
            Ci = C[i]
            for k in range(s):
                a = Ai[k]
                if a:
                    Bk = B[k]
                    for j in range(s):
                        Ci[j] += a * Bk[j]
        return C
    R = [[1 if i == j else 0 for j in range(m + 1)] for i in range(m + 1)]
    base = T
    e = n
    while e:
        if e & 1:
            R = mul(R, base)
        base = mul(base, base)
        e >>= 1
    return R[0][0]


def walks_on_path(k, length):
    """Number of walks of given length on path 0..k from 0 to 0."""
    m = k
    v = [0] * (m + 1)
    v[0] = 1
    for _ in range(length):
        w = [0] * (m + 1)
        for i in range(m + 1):
            if v[i]:
                if i - 1 >= 0:
                    w[i - 1] += v[i]
                w[i] += v[i]
                if i + 1 <= m:
                    w[i + 1] += v[i]
        v = w
    return v[0]


def central_trinomial(n):
    """Walks of length n on the INFINITE line from 0 to 0 (steps -1,0,+1)."""
    from collections import defaultdict
    d = {0: 1}
    for _ in range(n):
        nd = defaultdict(int)
        for p, c in d.items():
            nd[p - 1] += c
            nd[p] += c
            nd[p + 1] += c
        d = nd
    return d[0]


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 9
    print("=== (A) corner of T_n^n vs 2^(n(n+1)/2) ===")
    for n in range(1, nmax + 1):
        c = T_power_corner(n)
        t = 2 ** (n * (n + 1) // 2)
        print(f"n={n}: corner={c}  target={t}  match={c == t}")

    print()
    print("=== (B) f(k) = walks of length k on path 0..k from 0 to 0 ===")
    for k in range(1, nmax + 1):
        f = walks_on_path(k, k)
        print(f"k={k}: f(k)={f}  2^k={2**k}  equal={f == 2**k}")

    print()
    print("=== (C) is the corner just the central trinomial coefficient? ===")
    for n in range(1, nmax + 1):
        c = T_power_corner(n)
        ct = central_trinomial(n)
        print(f"n={n}: corner={c}  central_trinomial={ct}  equal={c == ct}")

    print()
    print("=== (D) product of f(k) vs corner ===")
    prod = 1
    for n in range(1, nmax + 1):
        prod *= walks_on_path(n, n)
        c = T_power_corner(n)
        print(f"n={n}: prod f(k)={prod}  corner={c}  equal={prod == c}")


if __name__ == "__main__":
    main()
