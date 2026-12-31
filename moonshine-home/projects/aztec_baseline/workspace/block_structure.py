"""Check whether the Kasteleyn matrix of AZ(n), ordered by level t = i+j+1,
is block tridiagonal with CONSTANT off-diagonal blocks.

If so, |det K_n| is governed by a constant-coefficient linear recursion in the
number of levels, which is a genuine route to evaluating the determinant.
"""
import sys


def cells(n):
    return [(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n]


def build(n):
    """Return (black, white, K) with rows/cols ordered by (t, d)."""
    C = cells(n)
    Cset = set(C)
    black, white = [], []
    for (i, j) in C:
        t, d = i + j + 1, i - j
        if (i + j) % 2 == 0:
            black.append((t, d, i, j))
        else:
            white.append((t, d, i, j))
    black.sort()
    white.sort()
    bidx = {(i, j): k for k, (t, d, i, j) in enumerate(black)}
    widx = {(i, j): k for k, (t, d, i, j) in enumerate(white)}
    K = [[0] * len(white) for _ in range(len(black))]
    for (i, j) in C:
        for (di, dj) in ((1, 0), (0, 1)):
            p, q = (i, j), (i + di, j + dj)
            if q not in Cset:
                continue
            # Kasteleyn sign: vertical edge with white lower endpoint -> -1
            if p in bidx:
                b, w = p, q
            else:
                b, w = q, p
            s = 1
            if b[0] == w[0]:  # vertical edge (same column i)
                lower = b if b[1] < w[1] else w
                if lower in widx:
                    s = -1
            K[bidx[b]][widx[w]] = s
    return black, white, K


def level_blocks(black, white, K):
    """Group rows/cols by level t; return dict t -> (row slice, col slice)."""
    bt, wt = {}, {}
    for k, (t, d, i, j) in enumerate(black):
        bt.setdefault(t, []).append(k)
    for k, (t, d, i, j) in enumerate(white):
        wt.setdefault(t, []).append(k)
    return bt, wt


def submatrix(K, rows, cols):
    return [[K[r][c] for c in cols] for r in rows]


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    for n in range(1, nmax + 1):
        black, white, K = build(n)
        bt, wt = level_blocks(black, white, K)
        blevels = sorted(bt)
        wlevels = sorted(wt)
        print(f"=== n={n}: {len(black)}x{len(white)} ===")
        print(f"  black levels {blevels}")
        print(f"  white levels {wlevels}")
        print(f"  black block sizes {[len(bt[t]) for t in blevels]}")
        print(f"  white block sizes {[len(wt[t]) for t in wlevels]}")

        # collect superdiagonal blocks: black level t -> white level t+1
        sup = {}
        for t in blevels:
            if t + 1 in wt:
                sup[t] = submatrix(K, bt[t], wt[t + 1])
        # collect subdiagonal blocks: black level t -> white level t-1
        sub = {}
        for t in blevels:
            if t - 1 in wt:
                sub[t] = submatrix(K, bt[t], wt[t - 1])

        # check constancy of superdiagonal blocks
        vals = list(sup.values())
        same_sup = all(v == vals[0] for v in vals) if vals else True
        vals2 = list(sub.values())
        same_sub = all(v == vals2[0] for v in vals2) if vals2 else True
        print(f"  superdiag blocks: {len(vals)} present, all equal? {same_sup}")
        print(f"  subdiag  blocks: {len(vals2)} present, all equal? {same_sub}")
        if not same_sup:
            for t, v in sup.items():
                print(f"    t={t}: {v}")
        if not same_sub:
            for t, v in sub.items():
                print(f"    t={t}: {v}")
        # any block outside the tridiagonal band?
        off = 0
        for t in blevels:
            for t2 in wlevels:
                if abs(t - t2) != 1:
                    M = submatrix(K, bt[t], wt[t2])
                    if any(any(row) for row in M):
                        off += 1
        print(f"  nonzero blocks outside |t-t'|=1 band: {off}")
        print()


if __name__ == "__main__":
    main()
