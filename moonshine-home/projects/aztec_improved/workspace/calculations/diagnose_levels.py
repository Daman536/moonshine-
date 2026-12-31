"""Diagnose the t = i+j level structure of AZ(n) exactly."""
import sys


def cells_of(n):
    return {(i, j) for i in range(-n, n) for j in range(-n, n)
            if abs(2 * i + 1) + abs(2 * j + 1) <= 2 * n}


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    for n in range(1, nmax + 1):
        cells = cells_of(n)
        levels = {}
        for (i, j) in cells:
            levels.setdefault(i + j, []).append((i, j))
        print(f"\n=== n={n} : t = i+j levels ===")
        print(f"  t range: {min(levels)} .. {max(levels)}  (count {len(levels)})")
        for t in sorted(levels):
            cols = {(i + j) % 2 for (i, j) in levels[t]}
            print(f"    t={t:3d}: size={len(levels[t]):2d} "
                  f"colours={sorted(cols)} cells={sorted(levels[t])}")
        # alternative grading: t = i - j
        lv2 = {}
        for (i, j) in cells:
            lv2.setdefault(i - j, []).append((i, j))
        print(f"  --- alternative t = i-j ---")
        print(f"  t range: {min(lv2)} .. {max(lv2)}  (count {len(lv2)})")
        for t in sorted(lv2):
            cols = {(i + j) % 2 for (i, j) in lv2[t]}
            print(f"    t={t:3d}: size={len(lv2[t]):2d} colours={sorted(cols)}")


if __name__ == "__main__":
    main()
