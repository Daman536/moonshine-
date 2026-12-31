"""
Micro-check of the t-grading structure of the Kasteleyn matrix K_n of AZ(n).

Goal: decide whether the block-tridiagonal (in t = i+j+1) form of K_n has a
structure stable in n, which is the precondition for a Schur-complement
recursion proof of det K_n = 2^{n(n+1)/2}.

Facts to test:
  (F1) Every grid edge raises t = i+j+1 by exactly 1.
  (F2) Hence K_n is block tridiagonal with blocks A_t (within level t) and
       B_t (level t -> level t+1).
  (F3) Sizes of the levels t = -n .. n.
  (F4) Do the blocks A_t, B_t depend on n?  (Compare n and n+1.)
  (F5) Is the bipartite split (white/black by parity of i+j) compatible with
       the t-grading?  (t = i+j+1, so parity of t determines parity of i+j.)

Region: cell (i,j) in AZ(n) iff |2i+1| + |2j+1| <= 2n.
"""

import sys


def cells_of(n):
    return {(i, j)
            for i in range(-n, n)
            for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def t_of(cell):
    i, j = cell
    return i + j + 1


def check_F1(n):
    """Every grid edge raises t by exactly 1."""
    cells = cells_of(n)
    bad = []
    for (i, j) in cells:
        for (di, dj) in ((1, 0), (0, 1)):
            nb = (i + di, j + dj)
            if nb in cells:
                if t_of(nb) - t_of((i, j)) != 1:
                    bad.append(((i, j), nb))
    return bad


def levels(n):
    cells = cells_of(n)
    lev = {}
    for c in cells:
        lev.setdefault(t_of(c), []).append(c)
    return {t: sorted(v) for t, v in lev.items()}


def check_F5(n):
    """Parity of t equals parity of i+j+1; white = even i+j."""
    cells = cells_of(n)
    bad = []
    for c in cells:
        i, j = c
        if (t_of(c) % 2) != ((i + j + 1) % 2):
            bad.append(c)
    return bad


def block_signature(n):
    """Return, for each level t, the sorted list of (white_count, black_count)
    and the multiset of edge signs, so blocks can be compared across n."""
    cells = cells_of(n)
    lev = levels(n)
    sig = {}
    for t, vs in lev.items():
        w = sum(1 for c in vs if (c[0] + c[1]) % 2 == 0)
        b = len(vs) - w
        sig[t] = (w, b)
    return sig


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6

    print("=== F1: every grid edge raises t = i+j+1 by exactly 1 ===")
    for n in range(1, nmax + 1):
        bad = check_F1(n)
        print(f"n={n}: violations = {len(bad)}")

    print()
    print("=== F5: parity of t consistent with parity of i+j ===")
    for n in range(1, nmax + 1):
        bad = check_F5(n)
        print(f"n={n}: violations = {len(bad)}")

    print()
    print("=== F3: level sizes (white, black) per t ===")
    for n in range(1, nmax + 1):
        sig = block_signature(n)
        ts = sorted(sig)
        desc = " ".join(f"t={t}:{sig[t]}" for t in ts)
        print(f"n={n}: {desc}")

    print()
    print("=== F4: are level signatures stable in n?  (compare n vs n+1) ===")
    prev = None
    for n in range(1, nmax + 1):
        sig = block_signature(n)
        if prev is not None:
            common = sorted(set(sig) & set(prev))
            same = [t for t in common if sig[t] == prev[t]]
            diff = [t for t in common if sig[t] != prev[t]]
            print(f"n={n-1} -> n={n}: common levels {len(common)}, "
                  f"identical {len(same)}, differing {len(diff)}")
            if diff:
                print(f"    differing levels: "
                      f"{[(t, prev[t], sig[t]) for t in diff]}")
        prev = sig

    print()
    print("=== Level size formula check: |level t| for t = -n..n ===")
    for n in range(1, nmax + 1):
        lev = levels(n)
        sizes = [len(lev[t]) for t in sorted(lev)]
        print(f"n={n}: level sizes = {sizes}, total = {sum(sizes)}")


if __name__ == "__main__":
    main()
