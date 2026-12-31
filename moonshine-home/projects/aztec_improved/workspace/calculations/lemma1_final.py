"""Lemma 1 (region structure): final corrected verification.

Corrected facts established by diagnose_levels.py:
  * t = i+j levels range over -n-1 .. n-1  (2n+1 levels), NOT -n..n.
  * |L_t| = n iff t = n+1 (mod 2), else n+1.
  * each L_t is monochromatic: t even -> white (i+j even), t odd -> black.
  * t = i-j levels range over -n .. n (2n+1 levels), sizes n / n+1 alternating,
    monochromatic with t even -> white.

Checks (R1)..(R6) plus the corrected row-count proof of |W| = |B| = n(n+1).
"""
import sys


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def row_range(n, j):
    m = 2 * n - abs(2 * j + 1)
    assert m >= 1 and m % 2 == 1
    return -(m - 1) // 2, (m - 1) // 2, m


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 12
    print("Lemma 1 (region structure): FINAL corrected checks\n")

    all_ok = True
    for n in range(1, nmax + 1):
        cells = cells_of(n)
        W = {c for c in cells if (c[0] + c[1]) % 2 == 0}
        B = {c for c in cells if (c[0] + c[1]) % 2 == 1}

        r1 = (len(cells) == 2 * n * (n + 1))

        rows = {}
        for (i, j) in cells:
            rows.setdefault(j, []).append(i)
        js = sorted(rows)
        widths = [len(rows[j]) for j in js]
        expected = list(range(2, 2 * n + 1, 2)) + list(range(2 * n, 0, -2))
        r2 = (js == list(range(-n, n)) and widths == expected)

        r3 = (len(W) == n * (n + 1) and len(B) == n * (n + 1))

        # (R4) t = i+j : range -n-1..n-1, monochromatic, t even -> white
        lv = {}
        for c in cells:
            lv.setdefault(c[0] + c[1], set()).add((c[0] + c[1]) % 2)
        r4 = (sorted(lv) == list(range(-n - 1, n))
              and all(len(v) == 1 for v in lv.values())
              and all((t % 2 == 0) == (0 in lv[t]) for t in lv))

        # (R5) |L_t| = n iff t = n+1 (mod 2), else n+1
        sizes = {t: sum(1 for c in cells if c[0] + c[1] == t) for t in lv}
        r5 = all(sizes[t] == (n if (t - (n + 1)) % 2 == 0 else n + 1)
                 for t in lv)

        # (R5b) alternative grading t = i-j : range -n..n, same size rule
        lv2 = {}
        for c in cells:
            lv2.setdefault(c[0] - c[1], set()).add((c[0] + c[1]) % 2)
        sizes2 = {t: sum(1 for c in cells if c[0] - c[1] == t) for t in lv2}
        r5b = (sorted(lv2) == list(range(-n, n + 1))
               and all(len(v) == 1 for v in lv2.values())
               and all((t % 2 == 0) == (0 in lv2[t]) for t in lv2)
               and all(sizes2[t] == (n if (t - n) % 2 == 0 else n + 1)
                       for t in lv2))

        bip = True
        for (i, j) in cells:
            for di, dj in ((1, 0), (0, 1), (-1, 0), (0, -1)):
                nb = (i + di, j + dj)
                if nb in cells and ((i + j) % 2) == ((nb[0] + nb[1]) % 2):
                    bip = False
        r6 = bip

        ok = r1 and r2 and r3 and r4 and r5 and r5b and r6
        all_ok &= ok
        print(f"  n={n:2d}: cells={len(cells):4d} |W|={len(W):3d} |B|={len(B):3d} "
              f"R1={r1} R2={r2} R3={r3} R4={r4} R5={r5} R5b={r5b} R6={r6}")

    print(f"\n  ALL claims hold for n=1..{nmax}: {all_ok}")

    print("\n=== Row-count proof of |W| = |B| = n(n+1) ===")
    ok_sum = all(sum(2 * n - abs(2 * j + 1) + 1 for j in range(-n, n))
                 == 2 * n * (n + 1) for n in range(1, nmax + 1))
    print(f"  sum_j (2n-|2j+1|+1) = 2n(n+1) for n=1..{nmax}: {ok_sum}")
    ok_exc = True
    for n in range(1, nmax + 1):
        exc = []
        for j in range(-n, n):
            lo, hi, m = row_range(n, j)
            wc = sum(1 for i in range(lo, hi + 1) if (i + j) % 2 == 0)
            exc.append(wc - ((hi - lo + 1) - wc))
        pred = [1 if (row_range(n, j)[0] + j) % 2 == 0 else -1
                for j in range(-n, n)]
        if exc != pred or sum(exc) != 0:
            ok_exc = False
    print(f"  per-row excess matches closed form and sums to 0: {ok_exc}")


if __name__ == "__main__":
    main()
