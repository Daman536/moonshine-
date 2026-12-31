# Counterexample

## 2026-11-17T15:43:43Z UTC / rec-8c4b250e6cc87e3d / counterexample

Title: Signed recursion det B_n = 2^n det B_{n−1} is false: signs alternate (−,−,+,+,−,−) for n=1..6

Refuted claim (Lemma 4 as stated in references/notes/aztec_references.md): for n >= 1, det B_n = 2^n · det B_{n−1} with det B_0 := 1, where B_n is the signed biadjacency matrix (rows white = i+j even, cols black = i+j odd, signing 'vertical edge whose lower endpoint is white gets −1', all other edges +1).

Evidence: panel (0) of the first run of workspace/calculations/schur_two_level.py 6 (returncode 1, but this panel printed before the crash) gave signed determinants det B_n = −2, −8, 64, 1024, −32768, −2097152 for n = 1..6, against 2^n det B_{n−1} = 2, −8, −64, 1024, 32768, −2097152. Equality holds only for even n (n=2,4,6); for odd n (n=1,3,5) the signs are opposite. The sign pattern over n = 1..6 is −, −, +, +, −, −.

Mechanism/scope: the magnitudes agree with 2^{n(n+1)/2} (consistent with |det B_n| = 2^{n(n+1)/2} for n = 1..8 from biadjacency_check.py 8), so the failure is purely a sign/phase issue, plausibly tied to the parity-of-n dichotomy in the block families (odd n: A_k/C_k; even n: C_k^T/D_k). Consequence: Lemma 4 must be restated as det B_n = ε_n · 2^n · det B_{n−1} with a parity-dependent ε_n (candidate ε_n = (−1)^{⌈n/2⌉}, to be confirmed against n=1..6 and extended to n=7,8), or proved for |det B_n| with the sign handled separately.

Source refs:
- `sessions/session-6e2d0a1786/turns/round-ce901d0c2801.json.gz`
- `sessions/session-6e2d0a1786/messages.jsonl`
- `sessions/session-6e2d0a1786/tool_events.jsonl`

## 2026-11-17T15:49:39Z UTC / rec-cd62d6fbd784d0b5 / counterexample

Title: Project signing is not flat: 4-edge face product is -1, not +1

Refuted claim: the project Kasteleyn signing (sign -1 iff a vertical edge's lower endpoint is white, i.e. has even i+j; all other edges +1) is flat, i.e. the product of edge signs around every face equals (-1)^k for a face with 2k edges.

Construction: take a unit square with corners (i,j), (i+1,j), (i,j+1), (i+1,j+1). Its two vertical edges have lower endpoints (i,j) and (i+1,j), which are horizontally adjacent and hence of opposite colour. So the two vertical edges have signs s and -s, with product -s^2 = -1. The two horizontal edges each carry +1. Total product over the 4-edge face = (+1)^2 * (-1) = -1.

Kasteleyn's condition for a face with 2k edges requires product (-1)^k; here 2k = 4, so k = 2 and the requirement is (-1)^2 = +1. The product is -1, not +1, so the project signing is NOT flat.

Scope: this refutes the signing used throughout the project's determinant computations (|det K_n| and |det B_n| columns). It does not by itself refute the numerical identity |det B_n| = 2^{n(n+1)/2}; it removes the Kasteleyn justification for reading that determinant as the tiling count.

Source refs:
- `sessions/session-6e2d0a1786/turns/round-7e55bdd6e75d.json.gz`
- `sessions/session-6e2d0a1786/messages.jsonl`
- `sessions/session-6e2d0a1786/tool_events.jsonl`

## 2026-11-17T16:34:40Z UTC / rec-3639c79b25399d9f / counterexample

Title: Lemma 4' refuted: corner (T_n^n)[0][0] is the Motzkin sequence 1,2,4,9,21,51,127,323,835, not 2^{n(n+1)/2}

Refuted claim: (T_n^n)[0][0] = prod_{k=1}^{n} 2^k = 2^{n(n+1)/2}, where T_n is the (n+1)x(n+1) matrix with 1 on the diagonal and both off-diagonals (path 0..n with self-loops).

Run: workspace/calculations/lemma4prime_structure.py 9, returncode 0, stderr empty.

Panel (A), corner of T_n^n vs target:
n=1: corner=1, target=2, match=False; n=2: 2 vs 8 False; n=3: 4 vs 64 False; n=4: 9 vs 1024 False; n=5: 21 vs 32768 False; n=6: 51 vs 2097152 False; n=7: 127 vs 268435456 False; n=8: 323 vs 68719476736 False; n=9: 835 vs 35184372088832 False.

The corner sequence 1, 2, 4, 9, 21, 51, 127, 323, 835 is the Motzkin number sequence M_1..M_9 (walks on the nonnegative integers with steps -1, 0, +1 starting and ending at 0), not the target sequence.

Panel (B), f(k) = walks of length k on path 0..k from 0 to 0: 1, 2, 4, 9, 21, 51, 127, 323, 835 — equal to 2^k is False at every k = 1..9 (2^k = 2,4,8,16,32,64,128,256,512).

Panel (C), corner vs central trinomial coefficient: equal only at n=1 (1 vs 1); n=2: 2 vs 3; n=3: 4 vs 7; n=4: 9 vs 19; n=5: 21 vs 51; n=6: 51 vs 141; n=7: 127 vs 393; n=8: 323 vs 1107; n=9: 835 vs 3139 — all False.

Panel (D), prod_{k<=n} f(k) vs corner: equal only at n=1 (1 vs 1) and n=2 (2 vs 2); n=3: 8 vs 4; n=4: 72 vs 9; n=5: 1512 vs 21; n=6: 77112 vs 51; n=7: 9793224 vs 127; n=8: 3163211352 vs 323; n=9: 2641281478920 vs 835 — all False.

Consequence: the 'step-wise factorization' induction (multiply level factors 2^k to telescope to 2^{n(n+1)/2}) has no basis; the level factor f(k) is not 2^k, and the corner is not the product of the f(k). Lemma 4' as stated is false, and the level-path route to det B_n is closed.

Source refs:
- `sessions/session-7fdf5e19c6/turns/round-b015ab0d6b18.json.gz`
- `sessions/session-7fdf5e19c6/messages.jsonl`
- `sessions/session-7fdf5e19c6/tool_events.jsonl`

## 2026-11-17T16:34:40Z UTC / rec-d0496e26dfe87997 / counterexample

Title: Fact A refuted: permutation terms of det B_n split exactly evenly by sign (pos = neg, signed sum 0) for n=1..5

Refuted claim ('Fact A'): every nonzero permutation term in the expansion of det B_n carries the same sign, so |det B_n| equals the unsigned count of nonzero terms (the DP count).

Run: workspace/calculations/sign_check_extended.py 5, returncode 0, stderr empty. Output table (n, pos_terms, neg_terms, signed_sum, unsigned, all_same_sign):
n=1: 1, 1, 0, 2, False; n=2: 4, 4, 0, 8, False; n=3: 32, 32, 0, 64, False; n=4: 512, 512, 0, 1024, False; n=5: 16384, 16384, 0, 32768, False.

Positive and negative nonzero permutation terms are exactly equal in number at every n = 1..5, so the signed sum is 0 and the unsigned count is 2^{n(n+1)/2} (2, 8, 64, 1024, 32768). The unsigned DP count matching the target is therefore a fact about the unsigned term count, not about det B_n.

Consequence: the reduction |det B_n| = DP count is invalid; det B_n is not the unsigned count of nonzero terms. The earlier report of all_same_sign=True with pos=0, neg=8 at n=2 does not reproduce; the earlier level_path_signs.py run evidently had a sign-tracking/parity-convention bug (it reported pos=0 for n=1,2 and neg=0 for n=3,4 — a flipping convention, not uniformity).

Source refs:
- `sessions/session-7fdf5e19c6/turns/round-b015ab0d6b18.json.gz`
- `sessions/session-7fdf5e19c6/messages.jsonl`
- `sessions/session-7fdf5e19c6/tool_events.jsonl`

## 2026-11-18T07:42:16Z UTC / rec-250df751877d0832 / counterexample

Title: All-+1 unsigned biadjacency matrix is singular for n=1..7, refuting its identification as Kasteleyn matrix

From workspace/session_correction.md, real_state.py Panel B: the all-+1 biadjacency matrix of AZ(n) (rows = white cells with i+j even, columns = black cells with i+j odd, every edge entry +1) has determinant 0 for n=1..7. Since AZ(n) has a nonzero number of domino tilings for these n, an unsigned matrix with zero determinant cannot be the Kasteleyn matrix whose determinant magnitude counts perfect matchings. This refutes the prior Lemma 3 identification 'unsigned biadjacency matrix = Kasteleyn matrix' and forces Lemma 3 to be re-derived with the signed matrix plus a Pfaffian-orientation check. Scope: numerical n=1..7; the signed matrix is the one used in schur_correct.py.

Source refs:
- `sessions/session-63b7446871/turns/round-3df75c030f3d.json.gz`
- `sessions/session-63b7446871/messages.jsonl`
- `sessions/session-63b7446871/tool_events.jsonl`

## 2026-11-18T16:04:50Z UTC / rec-defdcf4b5920c204 / counterexample

Title: Counterexample to literal (-1)^n recursion in (u,v) ordering

Claim refuted: det B_n = (-1)^n 2^n det B_{n-1} as an ordering-independent statement for the signed biadjacency matrix. In the (u,v) ordering used by lemma4_v1.py, n=2 gives det B_2 = 8 and det B_1 = -2, so ratio = -4, while (-1)^2 2^2 = +4; n=3 gives det B_3 = 64 and det B_2 = 8, ratio = +8, while (-1)^3 2^3 = -8. The full ratio sequence n=1..6 is -2,-4,8,16,-32,-64, i.e. eps_n = (-1)^{floor((n+1)/2)}, not (-1)^n. The same script confirms |det B_n| = 2^{n(n+1)/2} for n=1..6. Later ordering comparison shows the sign is a permutation artifact: lex ordering gives (-1)^n 2^n and row-graded ordering gives +2^n. Thus the refutation is of the literal ordering-independent sign form, not of the magnitude recursion.

Source refs:
- `sessions/session-227338b551/turns/round-92bb2fc8c474.json.gz`
- `sessions/session-227338b551/messages.jsonl`
- `sessions/session-227338b551/tool_events.jsonl`

## 2026-11-18T16:18:15Z UTC / rec-52b0d7c3afb14f78 / counterexample

Title: Literal Lemma 4 fails in (u,v) ordering: eps has period 4

Refuted claim: det B_n = (-1)^n 2^n det B_{n-1} for the signed biadjacency matrix in the (u,v) ordering, where u=i+j, v=i-j, colour = parity of u, vertical (i-direction) edges +1, horizontal (j-direction) edges -1 iff the lower-j endpoint is white. Real run workspace/calculations/lemma4_v1.py 6 (returncode 0) gives det B_n = -2, 8, 64, 1024, -32768, 2097152 for n=1..6; ratios -2, -4, 8, 16, -32, -64; eps = ratio/2^n = -1,-1,1,1,-1,-1 = (-1)^{floor((n+1)/2)}, not (-1)^n. The script check det B_n == (-1)^n 2^n det B_{n-1} printed False, while |det B_n| == 2^{n(n+1)/2} printed True. Thus the literal sign recursion is false in this ordering; only the magnitude recursion is ordering-independent.

Source refs:
- `sessions/session-227338b551/turns/round-0c478034057e.json.gz`
- `sessions/session-227338b551/messages.jsonl`
- `sessions/session-227338b551/tool_events.jsonl`

## 2026-11-18T16:18:15Z UTC / rec-3ec3079c8d7b1210 / counterexample

Title: All-+1 unsigned biadjacency matrix is singular, refuting unsigned=Kasteleyn

Refuted claim: the unsigned all-+1 biadjacency matrix B_n (rows white cells, columns black cells) is the Kasteleyn matrix whose determinant magnitude counts domino tilings. Evidence from session_correction.md real_state.py: det B_n = 0 for n=1..7, while the tiling counts are 2, 8, 64, 1024, 32768, 2097152, 268435456. Since the tiling counts are nonzero, the unsigned matrix cannot be a Kasteleyn matrix for a graph with nonzero perfect matchings. Consequence: Lemma 3 must be restated with the signed biadjacency matrix; the sign pattern used in schur_correct.py must be checked as a valid Pfaffian orientation (odd-cycle condition). Scope: computational result from file read, not re-executed this turn.

Source refs:
- `sessions/session-227338b551/turns/round-0c478034057e.json.gz`
- `sessions/session-227338b551/messages.jsonl`
- `sessions/session-227338b551/tool_events.jsonl`

## 2026-11-19T02:51:41Z UTC / rec-cf6544803a9669e1 / counterexample

Title: All-+1 unsigned biadjacency is singular, refuting unsigned-matrix Kasteleyn identification

Claim refuted: the unsigned all-+1 biadjacency matrix B_n (rows white cells, columns black cells) is the Kasteleyn matrix whose determinant gives the domino-tiling count. real_state.py Panel B reports det = 0 for n=1..7 for the all-+1 matrix. Since AZ(n) has nonzero tiling count, a singular matrix cannot be the Kasteleyn matrix of a graph with nonzero perfect matchings. Consequence: the Lemma 3 statement 'unsigned biadjacency = Kasteleyn matrix' is in doubt; the signed biadjacency matrix must be used. Scope: numerical check n=1..7; the signed matrix in schur_correct.py gives |det B_n| = 2^{n(n+1)/2} for n=1..8, but its Pfaffian-orientation validity still needs checking.

Source refs:
- `sessions/session-227338b551/turns/round-a6e62bbc72f2.json.gz`
- `sessions/session-227338b551/messages.jsonl`
- `sessions/session-227338b551/tool_events.jsonl`

## 2026-11-19T02:51:41Z UTC / rec-39c714a6bb11ed9a / counterexample

Title: Ring block does not induce a perfect matching: det A=0 for n>=3

Refuted claim (previous hand-derived 'Lemma 4a'): the ring R_n = AZ(n) \ AZ(n-1) induces a perfect matching, so the ring block A = B_n[ring, ring] has det A = ±1. Real run lemma4_v5.py Panel C: n=2 ring 4x4 det A = 1; n=3 ring 6x6 det A = 0; n=4 ring 8x8 det A = 0; n=5 ring 10x10 det A = 0; n=6 ring 12x12 det A = 0. Thus the claim is false for n>=3. Consequence: the ring-Schur factorization det B_n = det A · det(M - E A^{-1} C) collapses for n>=3.

Source refs:
- `sessions/session-227338b551/turns/round-a6e62bbc72f2.json.gz`
- `sessions/session-227338b551/messages.jsonl`
- `sessions/session-227338b551/tool_events.jsonl`

## 2026-11-19T07:29:22Z UTC / rec-b0d8ee4fdbfda019 / counterexample

Title: (u,v) ordering refutes det B_n = (-1)^n 2^n det B_{n-1}

Ran workspace/calculations/lemma4_v1.py 6 (returncode 0). Output table: n=1: |W|=|B|=2, det B_n=-2, target 2, ratio -2, eps=-1; n=2: 6,6, det=8, target 8, ratio -4, eps=-1; n=3: 12,12, det=64, target 64, ratio 8, eps=1; n=4: 20,20, det=1024, target 1024, ratio 16, eps=1; n=5: 30,30, det=-32768, target 32768, ratio -32, eps=-1; n=6: 42,42, det=2097152, target 2097152, ratio -64, eps=-1. The script's check 'det B_n == (-1)^n 2^n det B_{n-1} for n=1..6' printed False; the check '|det B_n| == 2^{n(n+1)/2} for n=1..6' printed True. Explicit failure at n=2: det B_2=8, det B_1=-2, ratio=-4, while (-1)^2 2^2=4. The observed eps pattern is -1,-1,1,1,-1,-1 = (-1)^{floor((n+1)/2)}, not (-1)^n. This refutes the original ordering-independent sign recursion in the (u,v) ordering; it does not refute the magnitude identity.

Source refs:
- `sessions/session-227338b551/turns/round-e8c6a432dde8.json.gz`
- `sessions/session-227338b551/messages.jsonl`
- `sessions/session-227338b551/tool_events.jsonl`

## 2026-11-19T16:20:17Z UTC / rec-5f74d366ab436437 / counterexample

Title: All-+1 biadjacency matrix is singular, refuting unsigned Kasteleyn identification

session_correction.md records real_state.py Panel B: for the all-+1 biadjacency matrix with rows = white cells (i+j even) and columns = black cells (i+j odd), det = 0 for n=1..7. Therefore the unsigned matrix is not the object whose determinant equals the tiling count, and the earlier Lemma 3 statement 'unsigned biadjacency matrix = Kasteleyn matrix' is in doubt. The signed matrix (horizontal edges signed by colour of lower cell) is the one for which |det B_n|=2^{n(n+1)/2} for n=1..8 and det B_n=(-1)^n 2^n det B_{n-1} were recorded. Scope: read from session_correction.md, not re-run in this turn.

Source refs:
- `sessions/session-97d67a6264/turns/round-2ebf1b3e70bb.json.gz`
- `sessions/session-97d67a6264/messages.jsonl`
- `sessions/session-97d67a6264/tool_events.jsonl`

## 2026-11-20T13:25:20Z UTC / rec-0a6c032748340df7 / counterexample

Title: Counterexample to Gram identity B_n B_n^T = B_n^T B_n = 2I for n>=2

Claim tested: for the signed biadjacency matrix B_n of AZ(n), B_n B_n^T = B_n^T B_n = 2 I_{n(n+1)}. Real run lemma4_v13_gram.py 8: panel A shows B^T B == 2I and B B^T == 2I True only at n=1; False for n=2..8. Panel E (Kronecker algebra end-to-end) gives the same failure. Trace obstruction: for n=3, A_3={-2,-1,0,1}, Bs_3={-2,-1,0}; U has one zero row, tr(U^T U)=3, tr(L^T L)=3, so tr(U^T U + L^T L)=6 != q=3; hence U^T U + L^T L = I_q is impossible by trace alone. The Gram identity is also inconsistent with the SNF conjecture: B B^T = 2I would force every invariant factor of B_n to equal 2, whereas SNF(B_n) (verified numerically n<=5) has n^2 ones. Thus the Gram identity is false and the route is dead.

Source refs:
- `sessions/session-8d48d7e0bf/turns/round-2f555f51f2ed.json.gz`
- `sessions/session-8d48d7e0bf/messages.jsonl`
- `sessions/session-8d48d7e0bf/tool_events.jsonl`

## 2026-11-20T13:25:20Z UTC / rec-e251637800b0e6ad / counterexample

Title: Row-graded sign-free claim det B_n = +2^n det B_{n-1} is false

Claim carried in from the task prompt: in the row-graded (j,i) ordering, det B_n = +2^n det B_{n-1} sign-free. Reproduced in the same gauge: the ratios for n=2..7 are 4, -8, 16, -32, 64, -128, i.e. (-1)^n 2^n, not +2^n. Also lemma4_v8_rowgraded.py's premise 'D_j = (-1)^j T_{s_j} for every row j' fails: the staircase form holds only at the two extreme rows. Thus the sign-free row-graded claim is false.

Source refs:
- `sessions/session-8d48d7e0bf/turns/round-2f555f51f2ed.json.gz`
- `sessions/session-8d48d7e0bf/messages.jsonl`
- `sessions/session-8d48d7e0bf/tool_events.jsonl`

## 2026-12-15T10:36:00Z UTC / rec-62f44b430ab6e387 / counterexample

Title: No disjoint 2x2 block decomposition of AZ(n) for n>=2

Panel C exhaustive search for a decomposition of AZ(n) into disjoint 2x2 blocks fully contained in the region. n=1: |AZ|=4, number of 2x2 blocks fully inside=1, number of decompositions into disjoint 2x2 blocks=1. n=2: |AZ|=12, blocks=5, decompositions=0. n=3: |AZ|=24, blocks=13, decompositions=0. n=4: |AZ|=40, blocks=25, decompositions=0. Thus for n>=2 there is no disjoint 2x2 block decomposition of AZ(n) with the tested axis-aligned block family. This is an exhaustive computational refutation for n<=4, not a general proof.

Source refs:
- `sessions/session-f2a321895b/turns/round-870cb936f179.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-15T10:36:00Z UTC / rec-e6b7bd40ffd12cf4 / counterexample

Title: Full 2x2 blocks inside a tiling overlap; sum_T 2^f(T) != A(n+1)

Panel F measured full 2x2 blocks (both dominoes internal to the block) per tiling. n=1: 2 tilings, f-distribution {1:2}, tilings with overlapping full blocks=0, sum_T 2^f(T)=4 vs A(2)=8 (match False). n=2: 8 tilings, f-distribution {2:6,3:2}, overlapping tilings=2, sum=40 vs A(3)=64 (False). n=3: 64 tilings, f-distribution {3:22,4:22,5:18,6:2}, overlapping tilings=40, sum=1232 vs A(4)=1024 (False). n=4: 1024 tilings, f-distribution {4:92,5:178,6:314,7:276,8:136,9:26,10:2}, overlapping tilings=886, sum=112768 vs A(5)=32768 (False). Witness at n=2: tiling (((-2,-1),(-2,0)),((-1,-2),(0,-2)),((-1,-1),(0,-1)),((-1,0),(0,0)),((-1,1),(0,1)),((1,-1),(1,0))) has full blocks with indices [(2,6,3,7),(3,7,4,8),(4,8,5,9)], which overlap. Mechanism: adjacent 2x2 blocks share two cells, and vertical dominoes can make both blocks full. This refutes both 'full blocks are disjoint' and 'sum_T 2^f(T)=A(n+1)'.

Source refs:
- `sessions/session-f2a321895b/turns/round-870cb936f179.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-16T10:43:27Z UTC / rec-3d1f8e0fd5e5b75f / counterexample

Title: Panel K fill-the-holes reduction refuted by nonuniform fibers

Panel K of derive_step2_structure.py tested the 'fill the holes' reduction: for each tiling T of AZ(k), remove crossing dominoes, expose the inner endpoints E, fill E by matchings, and reduce to a tiling of AZ(k-1). Output: k=1 #tilings AZ(1)=2, #distinct reduced=1, #tilings AZ(0)=1; fiber size distribution {2:1}; total multiplicity 2; A(1)*2^k=4; target 2^k=2. k=2 #tilings=8, #distinct reduced=2, #tilings AZ(1)=2; fiber {5:2}; total=10; A(2)*2^k=32; target 4. k=3 #tilings=64, #distinct reduced=8, #tilings AZ(2)=8; fiber {1:2,2:4,8:2}; total=26; A(3)*2^k=512; target 8. The reduction does not give uniform fibers; fiber sizes are 2, 5, and 1/2/8, and total multiplicity is not A(k)*2^k. This refutes the fill-the-holes reduction as a mechanism.

Source refs:
- `sessions/session-f2a321895b/turns/round-323fbfa07f57.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-16T10:43:27Z UTC / rec-2ae7867e61c366c8 / counterexample

Title: H1 refuted: AZ(n) has no disjoint 2x2 block partition for n>=2

Claim H1: AZ(n) is partitionable into disjoint 2x2 blocks. Exhaustive exact-cover test using blocks_in(S) and exact_cover in derive_step3_mechanism_search.py. Results: n=1 |AZ|=4, #full 2x2 blocks=1, partition exists True with block [(-1,-1),(-1,0),(0,-1),(0,0)]; n=2 |AZ|=12, #full blocks=5, partition exists False; n=3 |AZ|=24, #full blocks=13, partition exists False; n=4 |AZ|=40, #full blocks=25, partition exists False. Thus H1 is refuted for n>=2; AZ(2) has 12 cells but no 2x2 partition.

Source refs:
- `sessions/session-f2a321895b/turns/round-323fbfa07f57.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-16T10:43:27Z UTC / rec-e1f6aff137332231 / counterexample

Title: H2 refuted: no translate-plus-disjoint-2x2-blocks decomposition of AZ(n+1)

Claim H2: AZ(n+1) equals a translate of AZ(n) by some (a,b) plus (n+1) disjoint 2x2 blocks. Exhaustive search over shifts a,b in [-2,2] for n=1,2,3, requiring the translated AZ(n) to lie in AZ(n+1) and the remainder to be exactly covered by n+1 full 2x2 blocks. Output: n=1->2 shifts with a valid decomposition: []; n=2->3: []; n=3->4: []. No shift works. H2 is refuted.

Source refs:
- `sessions/session-f2a321895b/turns/round-323fbfa07f57.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-16T10:43:27Z UTC / rec-6e5e364c53aa630d / counterexample

Title: H4 refuted: translate-everything leaves an uncovered set with only 2 tilings

Claim H4: translate all dominoes of a tiling of AZ(n) by a unit direction delta, then fill the uncovered set U = AZ(n+1) \ (AZ(n)+delta); expected #tilings(U)=2^{n+1}. For n=1, all four deltas give |U|=8 and #tilings(U)=2, need 4. For n=2, all four deltas give |U|=12 and #tilings(U)=2, need 8. Example n=1, delta=(1,0): U = [(-2,-1),(-2,0),(-1,-2),(-1,-1),(-1,0),(-1,1),(0,-2),(0,1)]; tilings(U) = [(((-2,-1),(-1,-1)),((-2,0),(-1,0)),((-1,-2),(0,-2)),((-1,1),(0,1))), (((-2,-1),(-2,0)),((-1,-2),(0,-2)),((-1,-1),(-1,0)),((-1,1),(0,1)))]. Thus |U|=4(n+1) but #tilings(U)=2, not 2^{n+1}; H4 is refuted.

Source refs:
- `sessions/session-f2a321895b/turns/round-323fbfa07f57.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-17T12:34:22Z UTC / rec-fcf59db91d627857 / counterexample

Title: No disjoint axis-aligned 2x2 block decomposition of AZ(n) for n≥2

Refuted attempt H1, a partition of AZ(n) into disjoint axis-aligned 2x2 blocks. The consolidated report records Lemma A: no such decomposition exists for n≥2. The evidence is an alignment proof using rows j=-n and j=-n+1 together with exhaustive checks giving 1 partition at n=1 and 0 partitions at n=2,3,4. Consequence: any mechanism requiring a fixed disjoint 2x2 block decomposition of AZ(n) cannot work for n≥2. This negative result has not yet passed a verification call.

Source refs:
- `sessions/session-f2a321895b/turns/round-09a0df380dfd.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-17T12:34:22Z UTC / rec-eee01bb0e9f2b073 / counterexample

Title: Counterexamples to sum_T 2^{f(T)} = A(n+1)

The proposed doubling identity sum_T 2^{f(T)}=A(n+1) is reported false by the checks 4≠8, 40≠64, and 1232≠1024. This refutes that counting identity as a possible one-step mechanism; no further proof or verification is reported.

Source refs:
- `sessions/session-f2a321895b/turns/round-09a0df380dfd.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-17T12:35:04Z UTC / rec-59a53260284ad157 / counterexample

Title: Pending n=1 refutation of keep-and-fill mechanisms (hand derivation; script confirmation outstanding)

No scripts were run in this turn; the following refutation is a hand derivation from already-archived census data and is not yet a script-confirmed result. For AZ(n) = {(i,j): |2i+1|+|2j+1| <= 2n}, AZ(2) has 12 cells and decomposes as the central 2x2 block AZ(1) = {(-1,-1),(-1,0),(0,-1),(0,0)} together with four boundary dominoes L={(-2,-1),(-2,0)}, R={(1,-1),(1,0)}, B={(-1,-2),(0,-2)}, T={(-1,1),(0,1)}. The archived census reports 626 partial tilings of AZ(2), exactly 4 of which have 2^2=4 completions; these are precisely the size-2 pairs of boundary dominoes. Recomputing by hand: opposite pairs {L,R} and {B,T} leave the central 2x2 block, giving 2 completions each; adjacent pairs, e.g. {L,B}, give 4 completions (place T and tile the remaining 3x2 rectangle in 3 ways, or pair T's cells into the central block for 1 more), reproducing the census histogram {4 completions:4 pairs, 2 completions:2 pairs}. A keep-and-fill map would require two size-2 partial tilings S1,S2 of AZ(2), each with 4 completions, whose completion sets are disjoint so that the 2*4=8 outputs are distinct. But all 4-completion sets intersect: for example |{L,B} cap {B,R}|=3, |{L,B} cap {R,T}|=2, and |{L,B} cap {T,L}|=3 (by symmetry all pairs intersect). Hence the maximum union is 4+4-2=6<8. Therefore no keep-and-fill mechanism exists at n=1, independently of how S(T) is defined. This pending claim subsumes the failures of H3, H4, panel K, H7, H9, SHIFT, and SHIFT_ANNIHILATE as instances of keep-and-fill. Scope caveat: this is not yet verified by a persisted script and must not be cited as a verified conclusion before confirmation.

Source refs:
- `sessions/session-f2a321895b/turns/round-b22e39e7e256.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-17T12:36:00Z UTC / rec-95a5522f1094bf33 / counterexample

Title: Keep-and-fill mechanism refuted at n=1: any two admissible sources cover at most 6 of the 8 AZ(2) tilings

Claim refuted: a keep-and-fill mechanism could produce the AZ(2) tilings from partial tilings supported on the boundary of the central 2x2 block, with disjoint completion families. AZ(2) decomposes as the central 2x2 block plus four boundary domino positions L={(−2,−1),(−2,0)}, R={(1,−1),(1,0)}, B={(−1,−2),(0,−2)}, T={(−1,1),(0,1)}. The six size-2 boundary partial tilings have completions: opposite pairs {L,R} and {B,T} have 2 completions each; adjacent pairs {L,B},{B,R},{R,T},{T,L} have 4 completions each. This reproduces the archived census of 626 partial tilings with exactly 4 having 4 completions. Any two admissible (4-completion) sources intersect in at least 2 completions: 3 if they share a boundary domino and 2 for all four. Hence any two such sources cover at most 4+4−2=6 < 8 AZ(2) tilings, so no keep-and-fill mechanism exists at n=1. The turn states this single obstruction subsumes H3, H4, panel K, H7, H9, SHIFT, and SHIFT_ANNIHILATE. Status caveat: no script was run this turn; this is a hand derivation from archived census data pending confirmation by derive_step7_keepfill_refute.py.

Source refs:
- `sessions/session-f2a321895b/turns/round-b05a34181b25.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-17T12:41:14Z UTC / rec-ed158f23b38c1d62 / counterexample

Title: Lemma A: no disjoint axis-aligned 2×2 block decomposition of AZ(n) for n≥2

Claim refuted: AZ(n) admits a decomposition into disjoint axis-aligned 2×2 blocks for n≥2. Lemma A asserts that no such decomposition exists for n≥2; the report describes it as proved with an alignment argument and exhaustively checked, though no formal verifier call was made. Consequence: this kills the entire axis-aligned block-shuffling picture, including any construction based on disjoint 2×2 blocks. The explicit alignment proof is not reproduced in the report beyond this status.

Source refs:
- `sessions/session-f2a321895b/turns/round-eb288568c2aa.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-17T12:45:38Z UTC / rec-72b5ec620a355d49 / counterexample

Title: Lemma A: no disjoint 2x2 block decomposition of AZ(n) exists for n>=2

The proposed 2x2 block-decomposition route is refuted by Lemma A in the consolidated handoff: for n>=2, AZ(n) admits no decomposition into disjoint 2x2 blocks. Evidence reported: an alignment proof plus exhaustive checks giving 1,0,0,0 valid partitions for n=1,2,3,4 respectively. The only successful case is n=1; the route fails from n=2 onward, so any mechanism relying on disjoint axis-aligned 2x2 blocks cannot supply the induction step.

Source refs:
- `sessions/session-f2a321895b/turns/round-8c4c34749894.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-17T12:45:38Z UTC / rec-fa71fe8b8ca6f658 / counterexample

Title: Forced-domino, completion-product, and subtiling-count identifications refuted

The consolidated census refutes several local-count hypotheses. No forced dominoes occur through n<=4. The identity Σ_T 2^{f(T)}=A(n+1) fails in the recorded script check. A uniform completion rule also fails: only 4 of 626 partial tilings of AZ(2) and 922 of 752487 partial tilings of AZ(3) have 2^{n+1} completions. The reading '2^{n+1} = number of subtilings' is an n=1 coincidence: AZ(1) has n+1=2 dominoes, but the reading dies at k=3 because c3(empty)=0. These refutations rule out the local forced-domino and uniform subtiling-count mechanisms as induction steps.

Source refs:
- `sessions/session-f2a321895b/turns/round-8c4c34749894.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`

## 2026-12-17T13:37:47Z UTC / rec-4fba1534f02df790 / counterexample

Title: Endpoint chain cell c4(k−2) refutes the claim that both neighbours lie in AZ(k−2)

In (i,j) coordinates the bottom-right staircase chain is C4={c4(a′)=(a′,a′−k+1): a′=0,…,k−2}. The over-simplification that both candidate neighbours m1(a′)=(a′−1,a′−k+1) and m2(a′)=(a′,a′−k+2) lie in AZ(k−2) fails at the endpoint a′=k−2. Then m2(k−2)=(k−2,0); under (x,y)=(2i+1,2j+1) its level is (|2k−3|+|1|)/2=k−1, i.e. |x|+|y|=2k−2, not k−2. It is therefore a chain cell of the neighbouring quadrant (quadrant 1), not a shell cell of AZ(k−2), and in the layer-2 region it is unavailable because it is claimed by a tip. Concrete k=3 case: c4(1)=(1,−1) in (i,j), i.e. (x,y)=(3,−1), has neighbours (3,1) at level 2 (outside AZ(1)) and (0,−1) at level 1 (inside AZ(1)). At the other endpoint a′=0, m1(0) degenerates to the chain cell c3(0), the corner adjacency producing the exceptional N=3 at k=3. Scope: this is a local attachment-geometry correction and does not by itself settle (P) or (Q).

Source refs:
- `sessions/session-f2a321895b/turns/round-4583e1862208.json.gz`
- `sessions/session-f2a321895b/messages.jsonl`
- `sessions/session-f2a321895b/tool_events.jsonl`
