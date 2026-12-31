# Failed Path

## 2026-11-15T07:47:34Z UTC / rec-dec29cc39baea568 / failed_path

Title: Failed first modeling of AZ(n): |i|+|j| <= n-1 cell condition made both counters return 0

Goal: count tilings of AZ(n). First version of workspace/count_tilings.py defined the region as integer cells (i,j) = [i,i+1]x[j,j+1] with |i|+|j| <= n-1 (columns i in [-(n-1), n-1], column i having rows j with |j| <= n-1-|i|). For n = 1 this yields the single cell (0,0), an untilable region.

Evidence of failure: the script ran with returncode 0 but printed A(n) = 0 for n = 1..10, and the brute-force counter also returned 0 for n = 1..4 ('agree=True' on the wrong value).

Diagnosis: the bug was in the cell set, not the transfer logic. The correct condition is on cell centers, |i+0.5|+|j+0.5| <= n (equivalently |2i+1|+|2j+1| <= 2n), which is NOT equivalent to |i|+|j| <= n-1. Fix: rewrite column_rows as rem = 2n - |2i+1|, lo = -(rem+1)//2, hi = (rem-1)//2, and derive the brute-force cell set from the same cells_of(n) function.

Lesson: two 'independent' implementations that share the same erroneous region model provide no cross-validation at all — they only check the transfer/backtracking logic, not the geometric definition. Region sanity checks (area = 2n(n+1), AZ(1) = 4 cells) must be run before trusting agreement between counters.

Source refs:
- `sessions/session-c9e8124593/turns/round-c49e722f23a5.json.gz`
- `sessions/session-c9e8124593/messages.jsonl`
- `sessions/session-c9e8124593/tool_events.jsonl`

## 2026-11-15T07:50:57Z UTC / rec-f8281416ce7b3ee5 / failed_path

Title: Repeated failure to recover EKLP bad-domino coloring from memory; three candidate colorings refuted

Goal: obtain a rigorous, self-contained definition of the EKLP 'bad domino' and the destruction+slide rule needed for Lemmas 2-3 of the shuffling proof of A(n) = 2^n A(n-1).

Attempted routes and obstructions:
(1) Checkerboard coloring by parity of i+j: every domino (horizontal or vertical) covers one cell of each parity, so no domino is bad — cannot define bad dominoes.
(2) Coloring by parity of column i: bad dominoes would be exactly the vertical dominoes; by parity of row j: exactly the horizontal dominoes. Both classes are plentiful in the interior, contradicting the claimed localization of bad dominoes on staircase boundaries. Additionally AZ(2) admits a tiling with zero horizontal dominoes (shuffle_explore.py tiling 7), so 'bad = horizontal' is directly false.
(3) Attempt to find a 2-coloring of the square frame giving all four corner cells the same color: parity of j gives top-row parity n-1 and bottom-row parity -n, equal only if 2n-1 = 0 mod 2 (false); parity of i gives corners at i=-1 and i=0, different parities; parity of i+j gives corner parities n-2, n-1, -n-1, -n, not all equal. So no such 2-coloring exists in the square frame.
(4) Pure-translation slide model: refuted by shuffle_search.py (only 2-3 removable subsets per tiling instead of 2^n).
(5) 'Bad = row-end horizontal domino': refuted by shuffle_eklp.py (strictly interior horizontal dominoes ((-1,-1),(0,-1)) and ((-1,0),(0,0)) each occur in 2 tilings).

Lesson recorded: vague recollection of a classical theorem cannot serve as a proof basis; the definition must be derived from data or replaced by a route whose every step is mechanically checkable. Consequence: the main proof route is switched from R2 (EKLP shuffling) to R1 (Kasteleyn determinant), with R2 demoted to a cross-check.

Source refs:
- `sessions/session-c9e8124593/turns/round-d8282c650b69.json.gz`
- `sessions/session-c9e8124593/messages.jsonl`
- `sessions/session-c9e8124593/tool_events.jsonl`

## 2026-11-15T07:52:49Z UTC / rec-654ae3c681790fc6 / failed_path

Title: Pivot-pattern route to the Kasteleyn determinant evaluation: no canonical +-1/+-2 pattern, nesting fails

Goal: prove |det K_n| = 2^{n(n+1)/2} by exhibiting an explicit Bareiss elimination order in which every pivot is +-1 or +-2, with exactly n(n+1)/2 pivots of modulus 2.

Obstruction from workspace/kasteleyn_pivots.py (n <= 7, four orderings): the pivot multiset depends heavily on the cell ordering. Under lex ordering only a single pivot has modulus 2 and the rest are large (6, 22, 90, 136, 272, 568, 704, 960, 1024 for n=4), so the desired pattern does not exist in that order. Under the t- and d-orderings the first 2n pivots are n ones and n twos, but the remaining n(n-1) pivots are large and do NOT nest across n (n=3 large set contains 10, absent from the n=4 large set), so there is no layer-stable pivot sequence to induct on. Also corrected a bookkeeping error: in fraction-free Bareiss the determinant is the last pivot, not the product of all pivots, so 'prod |p_k| = 2^{n(n+1)/2}' is the wrong target.

Lesson: a proof cannot rest on 'the pivots happen to look like this' in a particular ordering; a structural statement (e.g. an explicit change of basis or a leading-principal-minor identity) is needed instead.

Source refs:
- `sessions/session-c9e8124593/turns/round-5c8adf1f22ed.json.gz`
- `sessions/session-c9e8124593/messages.jsonl`
- `sessions/session-c9e8124593/tool_events.jsonl`

## 2026-11-15T07:53:56Z UTC / rec-a93704ff3959c479 / failed_path

Title: Leading-principal-minor route to the Kasteleyn determinant evaluation refuted; Bareiss pivot-product bookkeeping bug found and fixed

Goal: prove |det K_n| = 2^{n(n+1)/2} for the Kasteleyn matrix K_n of AZ(n) (black rows = cells with i+j even, white columns = i+j odd, sign -1 on vertical edges whose lower cell is white) by a layer-stripping identity on leading principal minors in the t-ordering (both black rows and white columns sorted by (t,d) = (i+j+1, i-j)). Candidate lemma under test: |M_{2n}| = 2^n, where M_k is the leading k x k principal minor and N = n(n+1) is the order of K_n.

First version of workspace/leading_minors.py computed 'leading minors' as cumulative products of the raw Bareiss diagonal entries A^(k)_{kk}. This is invalid: once the fraction-free `prev` division has accumulated, the raw diagonal entries are not the ratios M_{k+1}/M_k, so their products are not leading principal minors. The buggy version printed |M_{2n}| = 2^n for n = 1..7 (a pure artifact) while simultaneously failing the sanity check |M_N| = |det K_n| (n=2 gave |M_N| = 192 instead of 8; n=3 gave 587202560 instead of 64). The sanity check is what exposed the bug.

Corrected version computes every M_k directly as the exact integer determinant (Bareiss) of the leading k x k submatrix; run with argument 7, returncode 0. Corrected verdict: the candidate lemma is FALSE — |M_{2n}| = 2 for every n = 1..7, not 2^n (match True only at n=1 where 2^1 = 2 coincidentally).

True leading-minor sequences (absolute values, t-ordering):
- n=1: [1, 1, 2]
- n=2: [1, 1, 1, 2, 2, 6, 8]
- n=3: [1, 1, 1, 1, 2, 2, 2, 10, 8, 8, 32, 56, 64]
- n=4: [1, 1, 1, 1, 1, 2, 2, 2, 2, 14, 8, 8, 8, 72, 136, 64, 64, 320, 704, 960, 1024]

Structure: the first n minors equal 1, then a block of 2's, then irregular values, ending at 2^{n(n+1)/2}. The leading 2n x 2n corner has minor exactly 2 for all n, i.e. it is a single unit of the structure rather than a layer. No nesting across n: the n=3 tail {8,8,32,56,64} is not a subsequence of the n=4 tail {8,8,8,72,136,64,64,320,704,960,1024}.

Conclusion: the leading-minor / layer-stripping route to the determinant evaluation is closed as a failed path; there is no layer-stable leading-minor identity to induct on. Lessons: (1) a sanity check tying a derived quantity back to an independently known value (here |M_N| = |det K_n|) is what catches bookkeeping errors — without it the artifact would have been recorded as a confirmed lemma; (2) fraction-free Bareiss pivots are not leading-principal-minor ratios once the prev division accumulates, so structural claims must not be built on raw pivot products; (3) this is the ninth documented failure mode in the project.

Source refs:
- `sessions/session-c9e8124593/turns/round-6bbeb3c7259b.json.gz`
- `sessions/session-c9e8124593/messages.jsonl`
- `sessions/session-c9e8124593/tool_events.jsonl`

## 2026-11-15T07:54:13Z UTC / rec-a40529fa594734f0 / failed_path

Title: Closed R1 failed paths: pivot-pattern proof and leading-minor/layer-stripping proof of |det K_n|

Two R1-family proof routes for |det K_n| = 2^{n(n+1)/2} are closed as failed.

(1) Pivot-pattern proof. Goal: an explicit Bareiss elimination order with all pivots +-1 or +-2 and exactly n(n+1)/2 pivots of modulus 2. Obstruction: the pivot multiset is strongly ordering-dependent. Under lex ordering only one pivot has modulus 2 (n=4 pivots include 6, 22, 90, 136, 272, 568, 704, 960, 1024); under t-ordering the first 2n pivots are n ones and n twos but the remaining n(n-1) pivots are large and do not nest across n (n=3 large set contains 10, absent from the n=4 large set). No canonical, layer-stable pattern exists to induct on.

(2) Leading-minor / layer-stripping proof. Candidate lemma |M_{2n}| = 2^n (M_k the leading k x k principal minor in the t-ordering, N = n(n+1) the order of K_n) is FALSE: direct exact determinants give |M_{2n}| = 2 for every n = 1..7, matching 2^n only coincidentally at n=1. True sequences (absolute values, t-ordering): n=1 [1,1,2]; n=2 [1,1,1,2,2,6,8]; n=3 [1,1,1,1,2,2,2,10,8,8,32,56,64]; n=4 [1,1,1,1,1,2,2,2,2,14,8,8,8,72,136,64,64,320,704,960,1024]. Structure: first n minors equal 1, then a block of 2's, then irregular values ending at 2^{n(n+1)/2}; no nesting across n (n=3 tail {8,8,32,56,64} is not a subsequence of the n=4 tail).

Methodological lesson: cumulative products of raw Bareiss diagonal entries are not leading principal minors once the fraction-free prev division accumulates; only the final entry equals the determinant. The buggy version falsely printed |M_{2n}| = 2^n for n=1..7 while failing the |M_N| = |det K_n| sanity check (n=2 gave 192 instead of 8; n=3 gave 587202560 instead of 64). A sanity check tying an intermediate quantity to an independently known final value is what catches such artifacts.

Source refs:
- `sessions/session-c9e8124593/turns/round-9a8a9db15457.json.gz`
- `sessions/session-c9e8124593/messages.jsonl`
- `sessions/session-c9e8124593/tool_events.jsonl`

## 2026-11-15T07:54:13Z UTC / rec-de6335bb4fb7e1cf / failed_path

Title: Closed R2 failed paths: four refuted candidate definitions of EKLP bad dominoes and the slide

Four R2-family attempts to pin down the EKLP destruction+slide structure are closed as failed.

(1) Checkerboard coloring by parity of i+j: every domino covers one cell of each parity, so no domino is bad — cannot define bad dominoes.
(2) Row/column parity colorings: parity of column i makes bad dominoes exactly the vertical ones, parity of row j exactly the horizontal ones; both classes are plentiful in the interior, contradicting localization on staircase boundaries. Directly refuted by an AZ(2) tiling with zero horizontal dominoes (all six vertical), so 'bad = horizontal' is false.
(3) 'Bad = horizontal domino at a row end': refuted by strictly interior horizontal dominoes ((-1,-1),(0,-1)) and ((-1,0),(0,0)), each occurring in 2 of the 8 AZ(2) tilings.
(4) Slide-as-pure-translation: for each AZ(2) tiling, subsets S of 4 dominoes whose removal leaves a translate of AZ(1) number only 2 or 3 per tiling (counts 2,2,3,2,2,3,2,2), far too few to generate the required 2^n = 4 factor. Positive residue: the four tip dominoes adjacent to the extreme corners, ((-2,-1),(-2,0)), ((-1,-2),(0,-2)), ((-1,1),(0,1)), ((1,-1),(1,0)), appear in removable subsets with multiplicity 12 versus 2 for all others, suggesting the destruction step starts near the four tips.

Also recorded: no 2-coloring of the square frame makes all four corner cells the same color (parity of j gives n-1 vs -n; parity of i gives -1 vs 0; parity of i+j gives n-2, n-1, -n-1, -n). Cell-count constraint: |AZ(n)| - |AZ(n-1)| = 4n cells = 2n dominoes, while the EKLP word has only n bits, so the slide is not a cell-set bijection and cell counts alone do not determine the bad-domino count.

Source refs:
- `sessions/session-c9e8124593/turns/round-9a8a9db15457.json.gz`
- `sessions/session-c9e8124593/messages.jsonl`
- `sessions/session-c9e8124593/tool_events.jsonl`

## 2026-11-15T07:55:26Z UTC / rec-b5500cebf148afc4 / failed_path

Title: Closed: naive restriction/deletion route to the EKLP 2^n-to-1 map (no tiling restricts, no 2n-domino subset leaves AZ(n-1))

Goal: obtain the 2^n-to-1 destruction map of the EKLP shuffling proof (Lemmas 2-3) by the most assumption-free construction available: since AZ(n-1) ⊂ AZ(n) literally, take the dominoes of a tiling T of AZ(n) that lie inside AZ(n-1) and ask whether they tile AZ(n-1); equivalently, look for a 2n-domino subset S of T with cells(AZ(n)) minus cells(S) = AZ(n-1).

Evidence of failure (workspace/slide_search.py, n=3, returncode 0): 0 of 64 tilings of AZ(3) have their inside-dominoes tiling AZ(2); 0 of 64 tilings admit any 6-domino subset whose complement is exactly AZ(2). The map is not merely not 2^n-to-1 — it is empty.

Obstruction: the destruction step is a deformation, not a deletion. Removing bad dominoes leaves a region that is not AZ(n-1) and must be slid/rotated into AZ(n-1); no purely set-theoretic deletion can produce the nested region. This also explains why the earlier pure-translation model (shuffle_search.py: only 2-3 removable subsets per AZ(2) tiling) failed.

Lesson: cell-count bookkeeping (|AZ(n)|-|AZ(n-1)| = 4n cells = 2n dominoes) constrains the size of the removed set but says nothing about the shape of the complement; the slide must be an explicit local move rule, and the correct object to search for is a sequence of elementary local moves (90-degree rotations of domino pairs in 2x2 blocks), not a subset whose complement is already AZ(n-1).

Source refs:
- `sessions/session-c9e8124593/turns/round-b5c55d6d5339.json.gz`
- `sessions/session-c9e8124593/messages.jsonl`
- `sessions/session-c9e8124593/tool_events.jsonl`

## 2026-11-15T07:55:46Z UTC / rec-309670624ad3b932 / failed_path

Title: Consolidated closed-path list (ten failure modes) for the Aztec diamond proof

Ten documented, reproducible failed routes toward proving A(n) = 2^{n(n+1)/2}:
1. Region modeling error: defining cells by |i|+|j| <= n-1 instead of the cell-center condition |2i+1|+|2j+1| <= 2n; both 'independent' counters shared the error, so cross-validation failed silently (A(n)=0 for all n).
2. Checkerboard coloring by parity of i+j: every domino covers one cell of each parity, so no domino is bad.
3. Row/column parity colorings: 'bad' dominoes would be all vertical (column parity) or all horizontal (row parity), plentiful in the interior, contradicting staircase localization; AZ(2) has a tiling with zero horizontal dominoes.
4. 'Bad = row-end horizontal domino': refuted by strictly interior horizontal dominoes ((-1,-1),(0,-1)) and ((-1,0),(0,0)), each in 2 of 8 AZ(2) tilings.
5. Slide-as-pure-translation: only 2-3 deletable 4-domino subsets per AZ(2) tiling (counts 2,2,3,2,2,3,2,2), far too few for a 2^n factor.
6. Pivot-pattern proof of |det K_n|: pivot multiset strongly ordering-dependent (lex ordering gives only one modulus-2 pivot; t-ordering gives n ones and n twos then large non-nesting pivots), so no canonical layer-stable pattern to induct on.
7. Leading-minor layer-stripping: candidate |M_{2n}| = 2^n is false — |M_{2n}| = 2 for all n=1..7; no nesting across n (n=3 tail {8,8,32,56,64} not a subsequence of the n=4 tail).
8. Bareiss cumulative-product artifact: raw diagonal entries are not leading-principal-minor ratios once the fraction-free prev division accumulates; the buggy version falsely printed |M_{2n}| = 2^n for n=1..7 while failing the |M_N| = |det K_n| sanity check (n=2 gave 192 instead of 8; n=3 gave 587202560 instead of 64).
9. Naive restriction to nested AZ(n-1): 0 of 64 AZ(3) tilings have their inside-dominoes tiling AZ(2), and 0 of 64 admit any 6-domino subset whose complement is exactly AZ(2) — the destruction step is a deformation, not a deletion.
10. DP product-form induction: state space exponential and the product form is not closed under the induction step.

Methodological lessons: two implementations sharing a modeling assumption provide no cross-validation; fuzzy recall of a classical theorem's definitions is not a permissible proof foundation; a sanity check tying an intermediate quantity to an independently known final value is what catches artifacts.

Source refs:
- `sessions/session-c9e8124593/turns/round-0098e7ca5d9a.json.gz`
- `sessions/session-c9e8124593/messages.jsonl`
- `sessions/session-c9e8124593/tool_events.jsonl`

## 2026-11-15T07:57:05Z UTC / rec-534016d6aa7dec6b / failed_path

Title: Level-deletion slide refuted by cell count: extreme t-levels supply only 2n or 2n+2 cells, not the required 4n

Goal: realize the EKLP destruction step as a level-based slide in the (t,d) coordinates t = i+j+1, d = i-j, where AZ(n) = {(t,d) : |t| <= n, |d| <= n, t+d odd} and every grid edge changes t by exactly 1 (horizontal neighbor (i+1,j) -> (t+1,d+1); vertical neighbor (i,j+1) -> (t+1,d-1)). Candidate slide: map level t to t-1 for t > 0 and to t+1 for t < 0, keeping d fixed, so the image level range is |t| <= n-1 as required for AZ(n-1).

Obstruction (arithmetic check performed this turn): level t contains the d in [-n,n] with d = t+1 mod 2. Among the 2n+1 integers in [-n,n], one parity occurs n+1 times and the other n times; for t = n even, d must be odd and occurs n times; for t = n odd, d must be even and occurs n+1 times. Hence deleting the two extreme levels t = +-n removes 2n or 2n+2 cells, whereas |AZ(n)| - |AZ(n-1)| = 2n(n+1) - 2n(n-1) = 4n cells. The extreme levels supply at most half the required removed cells, so a pure level-deletion slide cannot produce AZ(n-1).

Lesson: the slide must both delete the extreme levels and translate the surviving cells inward along t; the 4n removed cells are the 2n (or 2n+2) extreme-level cells plus 2n more. This closes the level-shift design (workspace/level_slide.py) before any script was written, and is the eleventh documented failure mode.

Source refs:
- `sessions/session-c9e8124593/turns/round-9b1635f3a92e.json.gz`
- `sessions/session-c9e8124593/messages.jsonl`
- `sessions/session-c9e8124593/tool_events.jsonl`

## 2026-11-15T07:59:17Z UTC / rec-a5c95dab58bebf10 / failed_path

Title: block_recursion.py determinant computation invalid: inverted Kasteleyn sign produced det K = 0 for all n

Goal: compute det K_n by exact Bareiss elimination in the level (t = i+j+1) ordering and confirm |det K_n| = 2^{n(n+1)/2}, as the basis for a block-tridiagonal determinant recursion.

Obstruction: the script's signing rule was inverted. It assigned -1 to every vertical edge from a black cell (i,j) to (i,j+1), whereas the validated Kasteleyn signing assigns -1 only to vertical edges whose lower endpoint is white. Since the lower endpoint of a vertical edge from a black cell is black, the correct sign is +1. The result was det K = 0 for n = 1..8 (targets 2, 8, 64, 1024, 32768, 2097152, 268435456, 68719476736, all mismatched).

Evidence: run output shows 'n | |det K| | 2^{n(n+1)/2} | match' with 0 for every n and match False throughout, while the independent block-tridiagonality check reports 0 violations for n = 1..8, isolating the fault to the signing rather than the level structure.

Lesson: the sign convention must be copied verbatim from the validated kasteleyn_check.py rather than re-derived in each new script; a determinant of exactly 0 for all n is a signature of a signing/parity error, not of a genuine vanishing. The fix (vertical sign +1 when lower endpoint black, -1 when white) was identified but not applied this turn.

Source refs:
- `sessions/session-c9e8124593/turns/round-a8f5bb2c93d4.json.gz`
- `sessions/session-c9e8124593/messages.jsonl`
- `sessions/session-c9e8124593/tool_events.jsonl`

## 2026-11-15T08:00:21Z UTC / rec-d2a04f64b589d91d / failed_path

Title: tgrading.py v1: two-neighbour scan produced zero rows and det K = 0 for all n

Goal: verify the block-tridiagonal structure of the Kasteleyn matrix K_n in the t = i+j+1 grading and simultaneously confirm |det K_n| = 2^{n(n+1)/2} by exact Bareiss elimination.

Obstruction: the matrix construction loop scanned only the two positive neighbours (di,dj) in {(1,0),(0,1)} of each black cell. Because only black cells are used as rows, any black cell whose in-region neighbours lie in the negative directions received an all-zero row. Concretely for n=1 the black cell (0,0) has neighbours (1,0) and (0,1), both outside AZ(1), so its row vanished; the resulting 2x2 matrix was singular.

Evidence: run output for n = 1..6 shows tridiag_violations=0, diag_nonzero=0, path_violations=0 (so the structural claims were not the problem) but |det| = 0 against targets 2, 8, 64, 1024, 32768, 2097152, match=False for every n.

Lesson: a determinant that is exactly 0 for all n while the structural checks pass is a signature of a construction bug, not of genuine vanishing. The sanity check against the independently validated value 2^{n(n+1)/2} (from kasteleyn_check.py) is what exposed it. Also: when building a bipartite adjacency matrix by scanning only one colour, all four lattice directions must be scanned, since the opposite colour can lie in any direction.

Source refs:
- `sessions/session-c9e8124593/turns/round-7195916b96bb.json.gz`
- `sessions/session-c9e8124593/messages.jsonl`
- `sessions/session-c9e8124593/tool_events.jsonl`
