# Literature notes: the Aztec diamond theorem and two proof architectures

> 文献笔记（研究环境补给）。按题目约束：引用外部经典定理合法，但必须**陈述内容与出处，并逐条验证前提**。
> Note on project memory: earlier sessions may contain retracted claims. Re-run any script
> before relying on a reported value.

## Background terminology

- The region AZ(n) (rows 2,4,...,2n,2n,...,4,2; |x|+|y| ≤ n on cell centers) is the
  **order-n Aztec diamond**. The statement A(n) = 2^{n(n+1)/2} is the classical
  **Aztec diamond theorem**.
- Key references:
  - N. Elkies, G. Kuperberg, M. Larsen, J. Propp, "Alternating sign matrices and domino
    tilings", *J. Algebraic Combinatorics* **1** (1992), 111–132. (The four-quadrant
    set + 2^n = "the two routes" paper — route via domino shuffling.)
  - J. Propp, "Enumeration of matchings: problems and progress", in *New Perspectives in
    Algebraic Combinatorics*, Math. Sci. Res. Publ. 38 (1999); arXiv:math/9904150.
    (Survey; states the Aztec diamond theorem and its known proofs.)
  - P. W. Kasteleyn, "The statistics of dimers on a graph. I", *Physica* **27** (1961),
    1209–1225. (Origin of the determinant method for dimer/monomer-dimer systems.)

## Route 1 (RECOMMENDED — self-contained, premises already verified in-project)

Architecture: A(n) = |det B_n| by **Kasteleyn's theorem** (citation permitted) + one
**new lemma** (must be proved in-project, no citation exists) + induction.

### Kasteleyn's theorem (external classical theorem — premises must be verified)

**Statement.** Let G be a finite planar bipartite graph with bipartition (W, B), |W|=|B|.
Suppose the edges of G carry signs σ(e) ∈ {±1} such that the product of the signs around
the boundary of every bounded face with 2k edges equals (−1)^k (a *flat* or *Kasteleyn*
signing). Then the determinant of the signed bipartite adjacency matrix (rows W, columns B,
entry σ(e) on edge wb) has absolute value equal to the number of perfect matchings of G.

**Premises to verify in this project** (each is a small check, not a re-proof of Kasteleyn):
1. G = grid graph of AZ(n) is planar and bipartite, with |W| = |B| = n(n+1)
   (already verified: colors split the region evenly; area 2n(n+1) even).
2. The signing used in `biadjacency_check.py` (horizontal edges +1; a vertical edge gets −1
   iff its lower endpoint is white) is flat. Sketch of the uniform face check (DO IT
   YOURSELF, do not trust this note): every bounded face is a unit square whose two
   horizontal edges carry +1 and whose two vertical edges both have the same lower-endpoint
   cell, hence the same sign; product = (+1)·(−1)^{2m} ... complete the two-case
   computation and compare with (−1)^k for k=2.
3. Counting consequence: A(n) = |det B_n|. (Already empirically confirmed for n=1..8 by a
   real run of `workspace/calculations/biadjacency_check.py`; re-run it.)

### The new lemma (route 1's only gap — prove this session)

**(L)** For n ≥ 1: det B_n = 2^n · det B_{n−1}, where B_0 is the empty matrix, det B_0 := 1.

- Numeric sanity (against verified data): |det B_2| = 8 = 2^2·2; |det B_3| = 64 = 2^3·8.
- Known verified structure (real runs of `kasteleyn_blocks.py`, `print_blocks.py`,
  `t_grading_structure.py`): ordering cells by the grading t = i+j makes B_n block
  tridiagonal with zero diagonal blocks, level sizes alternating between n and n+1
  (parity pattern depends on the parity of n), and the off-diagonal blocks are,
  up to transposition and a fixed sign rule, the two parametric families
  A_k (k × (k+1), −1 on diagonal, +1 on superdiagonal) and
  C_k ((k+1) × k, +1 on diagonal, +1 on subdiagonal), with
  **n-independent block patterns** (only sizes grow with n).
- Suggested strategy: exact two-level block elimination (Schur complement) with the
  blocks kept symbolic in k; verify every intermediate identity numerically at n=2,3,4,5
  before trusting the general step; the elimination may mix two adjacent levels per step
  (the diagonal blocks vanish, so single-level elimination degenerates).
- An induction on n using (L) is LEGITIMATE under the problem's constraints: the
  induction step (L) is itself a substantive, separately-verified mathematical statement.

### Endgame assembly (numbered lemma discipline)

Lemma 1 (region structure): AZ(n) level decomposition, sizes, planarity, balance.
Lemma 2 (flatness): the project signing is Kasteleyn-flat on all bounded faces.
Lemma 3 (Kasteleyn application, cited): A(n) = |det B_n| with premises = Lemma 1 + 2.
Lemma 4 (recursion): (L) above, proved by block elimination.
Theorem: A(n) = 2^{n(n+1)/2} by Lemma 3 + Lemma 4 + induction + A(0)=1.
Each lemma goes through verify_correctness_logic (plus assumption/computation where
relevant); only then verify_overall(scope="final").

## Route 2 (ALTERNATIVE — definitional risk)

The EKLP paper (Elkies–Kuperberg–Larsen–Propp 1992) proves the theorem via a
combinatorial construction ("domino shuffling") relating tilings of AZ(n) and AZ(n−1).
The exact mechanism is **deliberately not summarized here**: it must be derived from
enumeration data (compare tilings of AZ(n) and AZ(n+1) for n = 1 → 2 → 3) and verified
by brute force before being used.

**WARNING.** This project's four attempts to reconstruct the construction from memory
were all refuted by enumeration. Do not attempt Route 2 unless you can state every
definition precisely and confirm it by exhaustive enumeration on AZ(2) and AZ(3) first.
A mis-remembered definition violates the problem's anti-hand-waving clause and produces
pseudo-proofs.

## Verified numerical footing (re-verify by running the scripts)

A(1..10) = 2, 8, 64, 1024, 32768, 2097152, 268435456, 68719476736, 35184372088832,
36028797018963968.
