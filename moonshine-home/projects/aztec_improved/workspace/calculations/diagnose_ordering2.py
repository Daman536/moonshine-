"""
Second-stage diagnostic for the ordering discrepancy.

diagnose_ordering.py reported:
    n=2: |det lex|=8  |det level|=4   target=8
    n=3: |det lex|=0  |det level|=2   target=64
    n=4: |det lex|=1  |det level|=9   target=1024
while also reporting "same matrix up to permutation: True".

That is impossible for a correct determinant routine.  det_selftest.py shows
count_tilings_fast.det_bareiss passes 45/45 tests, so the suspect is the LOCAL
bareiss_det defined inside diagnose_ordering.py.

This script:
  (A) imports the validated det_bareiss and recomputes both orderings;
  (B) cross-checks the local bareiss_det against det_bareiss on the same
      matrices, to localise the defect;
  (C) verifies the two matrices really are equal up to permutation by
      comparing sorted multisets of rows and of columns.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from count_tilings_fast import det_bareiss
from diagnose_ordering import build, bareiss_det as local_bareiss


def main():
    nmax = int(sys.argv[1]) if len(sys.argv) > 1 else 6
    print("=== (A) determinants via the VALIDATED det_bareiss ===")
    print(f"{'n':>3} {'|det lex|':>12} {'|det level|':>12} {'target':>12}  match")
    allok = True
    for n in range(1, nmax + 1):
        Bl, wl, bl = build(n, 'lex')
        Bv, wv, bv = build(n, 'level')
        dl = abs(det_bareiss(Bl))
        dv = abs(det_bareiss(Bv))
        target = 2 ** (n * (n + 1) // 2)
        ok = (dl == target and dv == target)
        allok &= ok
        print(f"{n:>3} {dl:>12} {dv:>12} {target:>12}  {ok}")

    print("\n=== (B) local bareiss_det vs validated det_bareiss ===")
    print(f"{'n':>3} {'local lex':>12} {'valid lex':>12} {'local lvl':>12} {'valid lvl':>12}")
    for n in range(1, nmax + 1):
        Bl, _, _ = build(n, 'lex')
        Bv, _, _ = build(n, 'level')
        print(f"{n:>3} {local_bareiss(Bl):>12} {det_bareiss(Bl):>12} "
              f"{local_bareiss(Bv):>12} {det_bareiss(Bv):>12}")

    print("\n=== (C) row/column multiset equality (permutation check) ===")
    for n in range(1, nmax + 1):
        Bl, wl, bl = build(n, 'lex')
        Bv, wv, bv = build(n, 'level')
        wl_idx = {c: k for k, c in enumerate(wl)}
        wv_idx = {c: k for k, c in enumerate(wv)}
        bl_idx = {c: k for k, c in enumerate(bl)}
        bv_idx = {c: k for k, c in enumerate(bv)}
        # row of Bl indexed by white cell c, reindexed into level column order
        rows_lex = {}
        for c in wl:
            rows_lex[c] = tuple(Bl[wl_idx[c]][bl_idx[d]] for d in bv)
        rows_lvl = {}
        for c in wv:
            rows_lvl[c] = tuple(Bv[wv_idx[c]][bv_idx[d]] for d in bv)
        same_rows = (rows_lex == rows_lvl)
        # column check
        cols_lex = {}
        for d in bl:
            cols_lex[d] = tuple(Bl[wl_idx[c]][bl_idx[d]] for c in wv)
        cols_lvl = {}
        for d in bv:
            cols_lvl[d] = tuple(Bv[wv_idx[c]][bv_idx[d]] for c in wv)
        same_cols = (cols_lex == cols_lvl)
        print(f"n={n}: rows identical as cell-indexed maps: {same_rows}; "
              f"cols identical: {same_cols}")

    print(f"\nVALIDATED DETERMINANTS MATCH TARGET for n=1..{nmax}: {allok}")
    return 0 if allok else 1


if __name__ == "__main__":
    sys.exit(main())
