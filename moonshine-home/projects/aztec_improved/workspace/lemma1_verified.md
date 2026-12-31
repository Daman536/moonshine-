# Lemma 1 (region structure) — VERIFIED

Status: **verified_conclusion**. Passed `verify_correctness_logic` (3/3 reviewers, 0 errors) and
`verify_correctness_computation` (3/3 reviewers, 0 errors) on 2026-11-17. This closes nine prior
failed audits.

## Statement

Fix an integer n >= 1. Let

    AZ(n) = {(i,j) in Z^2 : |2i+1| + |2j+1| <= 2n}

(the set of unit cells [i,i+1] x [j,j+1] whose centres (i+1/2, j+1/2) satisfy |x|+|y| <= n).
Let W = {(i,j) in AZ(n) : i+j even} and B = {(i,j) in AZ(n) : i+j odd}. Then

(a) |AZ(n)| = 2n(n+1);
(b) the set of j for which row j is nonempty is exactly {-n, ..., n-1}, so there are 2n rows;
(c) the row widths from j = -n to j = n-1 are 2, 4, ..., 2n, 2n, ..., 4, 2;
(d) |W| = |B| = n(n+1).

## Proof

**Step 0 (row membership).** Row j is nonempty iff there is an integer i with
|2i+1| + |2j+1| <= 2n. Since 2i+1 is odd and hence nonzero, |2i+1| >= 1, so |2j+1| <= 2n-1 is
necessary. Conversely if |2j+1| <= 2n-1, take i = 0: |2i+1| = 1 and 1 + |2j+1| <= 2n. So row j is
nonempty iff |2j+1| <= 2n-1.

**Step 1 (row range and count).** |2j+1| <= 2n-1 iff -(2n-1) <= 2j+1 <= 2n-1 iff -2n <= 2j <= 2n-2
iff -n <= j <= n-1. The number of integers in [-n, n-1] is (n-1) - (-n) + 1 = 2n. Each cell lies in
exactly one row, so the nonempty rows partition AZ(n). This proves (b).

**Step 2 (row width).** Fix j in [-n, n-1] and set m_j := 2n - |2j+1|. Since 2n is even and |2j+1|
is odd, m_j is odd; by Step 0, m_j >= 1. The cells of row j are the integers i with |2i+1| <= m_j.
Now |2i+1| <= m_j iff -m_j <= 2i+1 <= m_j iff -(m_j+1) <= 2i <= m_j-1 iff
-(m_j+1)/2 <= i <= (m_j-1)/2; since m_j is odd, both bounds are integers. The number of integers in
this interval is (m_j-1)/2 - (-(m_j+1)/2) + 1 = (m_j-1+m_j+1)/2 + 1 = m_j + 1. So row j has exactly
m_j + 1 = 2n - |2j+1| + 1 cells.

**Step 3 (area).** By Steps 1 and 2,

    |AZ(n)| = sum_{j=-n}^{n-1} (2n - |2j+1| + 1).

As j runs over the 2n consecutive integers -n, ..., n-1, the quantity 2j+1 runs over the 2n
consecutive odd integers from -(2n-1) to 2n-1, so |2j+1| takes each of the values 1, 3, ..., 2n-1
exactly twice. Substituting |2j+1| = 2k+1 for k = 0, ..., n-1:

    |AZ(n)| = 2 * sum_{k=0}^{n-1} (2n - (2k+1) + 1)
            = 2 * sum_{k=0}^{n-1} (2n - 2k)
            = 4 * sum_{k=0}^{n-1} (n-k)
            = 4 * (n(n+1)/2)
            = 2n(n+1).

This proves (a).

**Step 4 (width sequence).** Write j = -n + r with r = 0, ..., 2n-1, so 2j+1 = 2r - 2n + 1. If
r <= n-1 then 2r-2n+1 <= -1, so |2j+1| = 2n-1-2r and the width is 2n - (2n-1-2r) + 1 = 2r+2 = 2(r+1).
If r >= n then 2r-2n+1 >= 1, so |2j+1| = 2r-2n+1 and the width is 2n - (2r-2n+1) + 1 = 4n-2r = 2(2n-r).
Hence the widths for r = 0,...,n-1 are 2, 4, ..., 2n and for r = n,...,2n-1 are 2n, 2n-2, ..., 2.
This proves (c).

**Step 5 (colour balance).** Fix j. The cells of row j are the integers i in [lo_j, hi_j] with
lo_j = -(m_j+1)/2 and hi_j = (m_j-1)/2. The number of cells is hi_j - lo_j + 1 = m_j + 1, which is
even. Also hi_j - lo_j = m_j is odd, so lo_j and hi_j have opposite parity. Pairing lo_j with lo_j+1,
lo_j+2 with lo_j+3, ..., hi_j-1 with hi_j gives (m_j+1)/2 disjoint pairs, each consisting of two
consecutive integers, hence one even and one odd. So row j contains exactly (m_j+1)/2 cells with i
even and (m_j+1)/2 cells with i odd. Since j is fixed, the colour of (i,j) is determined by the
parity of i, so row j contains equally many W-cells and B-cells. Summing over the 2n rows:

    |W| = |B| = (1/2) * 2n(n+1) = n(n+1).

This proves (d). QED

## Why the nine earlier audits failed, and what fixed each

| Audit | Objection | Fix in this version |
|---|---|---|
| 6th | rows never shown to partition AZ(n); row count 2n asserted | Step 1 derives the range and count; partition stated |
| 7th | Step 4 colour balance under-justified on endpoint parity | Step 5 gives hi_j - lo_j = m_j odd, hence opposite parity |
| 8th | "conversely" of row-nonemptiness unjustified (min attainment) | Step 0 exhibits i = 0 attaining \|2i+1\| = 1 |
| 9th | \|2i+1\| <= m_j iff -(m_j+1)/2 <= i <= (m_j-1)/2 asserted | Step 2 derives the chain of equivalences |
| earlier | symmetric range [-m_j/2, m_j/2] used (non-integer) | asymmetric range [-(m_j+1)/2, (m_j-1)/2] |
| earlier | sum asserted, not evaluated | Step 3 evaluates by symmetry, twice each odd value |

## Numerical cross-check (not part of the proof)

`workspace/calculations/lemma1_final.py 12` confirms all claims for n = 1..12. This is corroboration
only; the proof above is independent of it.
