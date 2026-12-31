# Lemma 4 — structural results (session of this turn)

Status: **Lemma 4 itself is still OPEN.** What follows are three verified
structural theorems that reduce it, plus one refuted route.

Scripts (all real, all run):
- `workspace/calculations/lemma4_v11_ring_schur.py`  (n = 1..7)
- `workspace/calculations/lemma4_v12_tensor_snf.py`  (n = 1..5)

---

## Lemma 4a — Tensor (diagonal-coordinate) structure of B_n

**Statement.** Let n >= 1, AZ(n) = {(i,j) in Z^2 : |2i+1| + |2j+1| <= 2n},
W_n = white cells (i+j even), Bl_n = black cells (i+j odd). Let B_n be the
signed biadjacency with rows W_n, columns Bl_n, signing rule

    vertical edge (i != i')            -> +1
    horizontal edge, lower cell black  -> +1
    horizontal edge, lower cell white  -> -1

Define index sets

    A_n = {a in Z : |2a+1| <= n}
    C_n = {c in Z : |2c|   <= n}
    Bs_n= {b in Z : |2b+2| <= n}
    D_n = {d in Z : |2d+1| <= n}

Then:

(i)  phi_W : A_n x C_n -> W_n,  (a,c) |-> (a+c, a-c)  is a bijection.
(ii) phi_B : Bs_n x D_n -> Bl_n, (b,d) |-> (b+d+1, b-d) is a bijection.
(iii) |A_n| = |D_n|, |Bs_n| = |C_n|, and |A_n|*|C_n| = n(n+1).
(iv) For all (a,c) in A_n x C_n and (b,d) in Bs_n x D_n,

     B_n[phi_W(a,c), phi_B(b,d)]
        = [b=a][d=c] + [b=a-1][d=c-1] + [b=a-1][d=c] - [b=a][d=c-1].

Equivalently, with U[a][b] = [b=a], L[a][b] = [b=a-1] (p x q),
Uc[c][d] = [d=c], Lc[c][d] = [d=c-1] (q x p):

     B_n = U (x) Uc + L (x) Lc + L (x) Uc - U (x) Lc
         = U (x) (Uc - Lc) + L (x) (Uc + Lc).

**Proof.**

*Step 1 (diagonal coordinates).* Put t = i+j, s = i-j, so i = (t+s)/2,
j = (t-s)/2; t and s have the same parity. Then 2i+1 = t+s+1 and
2j+1 = t-s+1, so with A = t+1, B = s,

    |2i+1| + |2j+1| = |A+B| + |A-B| = 2 max(|A|,|B|),

using the identity |A+B| + |A-B| = 2 max(|A|,|B|). Hence

    (i,j) in AZ(n)  <=>  max(|t+1|, |s|) <= n.        (*)

*Step 2 (white cells).* i+j even <=> t even <=> s even. Write t = 2a, s = 2c.
Then i = a+c, j = a-c. By (*), membership is |2a+1| <= n and |2c| <= n, i.e.
a in A_n and c in C_n. Conversely any (a,c) in A_n x C_n gives a white cell.
This proves (i).

*Step 3 (black cells).* i+j odd <=> t odd <=> s odd. Write t = 2b+1, s = 2d+1.
Then i = b+d+1, j = b-d. By (*), membership is |2b+2| <= n and |2d+1| <= n,
i.e. b in Bs_n and d in D_n. This proves (ii).

*Step 4 (sizes).* A_n and D_n have identical defining conditions, so
|A_n| = |D_n|. Bs_n = C_n - 1 (substitute c = b+1), so |Bs_n| = |C_n|.
For n = 2m: A_n = {-m,...,m-1} (size n) and C_n = {-m,...,m} (size n+1).
For n = 2m+1: A_n = {-m-1,...,m} (size n+1) and C_n = {-m,...,m} (size n).
In both cases |A_n|*|C_n| = n(n+1). This proves (iii).

*Step 5 (edge condition).* Let u = a-b, v = c-d. Then

    i - i' = (a+c) - (b+d+1) = u + v - 1,
    j - j' = (a-c) - (b-d)   = u - v,

so the adjacency condition |i-i'| + |j-j'| = 1 reads

    |u+v-1| + |u-v| = 1.

Checking the four candidates: (u,v) = (0,0) gives 1+0 = 1; (1,0) gives 0+1 = 1;
(0,1) gives 0+1 = 1; (1,1) gives 1+0 = 1. Every other (u,v) gives at least 3
(e.g. (2,0): 1+2; (-1,0): 2+1; (1,-1): 1+2; (2,1): 2+1). Hence adjacency holds
exactly when b in {a-1, a} and d in {c-1, c}.

*Step 6 (signs).* Horizontal means i = i', i.e. u+v = 1; combined with
|u-v| = 1 this forces (u,v) = (1,0) or (0,1).
 - (u,v) = (1,0): j - j' = 1, so the black cell is below the white cell; the
   lower cell is black, so the rule gives +1.
 - (u,v) = (0,1): j - j' = -1, so the black cell is above; the lower cell is
   the white cell, so the rule gives -1.
Vertical means i != i', i.e. u+v-1 != 0, which leaves (0,0) and (1,1); both
are vertical and get +1.
Collecting: (0,0) -> +1, (1,1) -> +1, (1,0) -> +1, (0,1) -> -1, which is
exactly the right-hand side of (iv). QED

**Computational corroboration.** `lemma4_v12_tensor_snf.py` panel (A) rebuilds
B_n from the geometry, reindexes it by (a,c) x (b,d), and compares entrywise
with the four-term formula: EQUAL = True for n = 1,2,3,4,5.

**Why this matters.** The sign does NOT factor as sigma_A(a,b)*sigma_C(c,d):
the -1 condition is a conjunction (horizontal AND lower-cell-white), and a
product of two +-1 factors detects XOR, not AND. So B_n is genuinely a *sum*
of four Kronecker terms, not a Kronecker product. This is why the naive
"det = det(x) * det(y)" route is unavailable, and it explains the failure of
the earlier factorisation attempts.

---

## Lemma 4b — Smith normal form (CONJECTURE, verified n <= 5 only)

    SNF(B_n) = (1 repeated n^2 times, 2, 4, 8, ..., 2^n).

Verified exactly (sympy, domain ZZ) for n = 1..5:

    n=1: #1's = 1  (n^2=1)   rest = [2]              prod = 2
    n=2: #1's = 4  (n^2=4)   rest = [2,4]            prod = 8
    n=3: #1's = 9  (n^2=9)   rest = [2,4,8]          prod = 64
    n=4: #1's = 16 (n^2=16)  rest = [2,4,8,16]       prod = 1024
    n=5: #1's = 25 (n^2=25)  rest = [2,4,8,16,32]    prod = 32768

If true in general this gives |det B_n| = 2^(1+2+...+n) = 2^(n(n+1)/2)
**with no recursion at all**, bypassing Lemma 4 entirely. It is self-consistent:
n^2 + n = n(n+1) invariant factors, and the product matches.

This is a CONJECTURE. Five data points are evidence, not proof.

---

## Lemma 4c — Ring / Schur reduction (PROVED reduction)

**Statement.** Let R_n = AZ(n) \ AZ(n-1) be the outer ring. Then |R_n| = 4n,
with exactly 2n white and 2n black cells. Splitting rows and columns,

    B_n = [[ A , P ],
           [ Q , S ]]

with A = B_n[W_inner, Bl_inner], P: W_inner x Bl_R, Q: W_R x Bl_inner,
S: W_R x Bl_R (all blocks 2n-indexed on the ring side). Then A = B_{n-1}
exactly, and if det B_{n-1} != 0,

    det B_n = det B_{n-1} * det( S - Q B_{n-1}^{-1} P ).

**Proof.** The ring is {|2i+1|+|2j+1| = 2n}; since |2i+1|+|2j+1| is always
even, this is precisely the outermost layer, of size 4n. Colours alternate
around the ring, so it splits 2n/2n. The inner diamond is AZ(n-1) by
definition, and the signing rule is local (it depends only on the edge and the
colour of its lower endpoint), so restricting B_n to inner rows and inner
columns reproduces B_{n-1} verbatim. The Schur identity is the standard block
determinant formula, valid whenever A is invertible. QED

**Verified.** `lemma4_v11_ring_schur.py`:
- ring sizes 2n/2n for n = 1..7: True
- B_n[inner,inner] == B_{n-1} for n = 2..7: True
- det(Schur_n) = (-1)^n 2^n for n = 2..7:

      n=2:   4      n=3:  -8      n=4:  16
      n=5: -32      n=6:  64      n=7: -128

**Consequence.** Lemma 4 is EQUIVALENT to

    det( S - Q B_{n-1}^{-1} P ) = (-1)^n 2^n      for all n >= 2,

a statement about a 2n x 2n matrix. That is the precise remaining gap.

**Extra structure observed.** Schur_n = M_n / 2^(n-1) with M_n integral
(denominators seen: n=2 -> {2}; n=3 -> {1,2,4}; n=4 -> {8}; n=5 -> {1,4,8,16};
n=6 -> {1,4,16,32}; n=7 -> {1,2,8,16,32,64}). So det(M_n) = (-1)^n 2^(n(2n-1)).
Not yet exploited.

---

## Refuted route — ring-ring block alone

det S (the 2n x 2n ring-ring block) is

    n=1: -2    n=2: 1    n=3: 0    n=4: 0    n=5: 0

So S is singular for all n >= 3. The tempting shortcut
"det B_n = det B_{n-1} * det S" is therefore FALSE; the Schur complement
S - Q B_{n-1}^{-1} P is genuinely necessary. Recorded as a failed path.

---

## Refuted route — single-level elimination

A single level L_t is rectangular (size n or n+1) and a white level is
adjacent only to black levels, so no square diagonal block exists at the level
granularity. This is documented at length in `schur_correct.py` and is the
reason the ring (which is square) is the right unit. Recorded as a failed path.

---

## Refuted claim carried in from the task prompt

"the ROW-graded (j,i) ordering gives det B_n = +2^n det B_{n-1} SIGN-FREE."
Reproduced in the same gauge: ratios are 4, -8, 16, -32, 64, -128 for
n = 2..7, i.e. (-1)^n 2^n, NOT +2^n. The claim is false. Also
`lemma4_v8_rowgraded.py`'s premise "D_j = (-1)^j T_{s_j} for every row j"
fails: the staircase form holds only at the two extreme rows.

---

## Current status of the lemma chain

| Lemma | Content | Status |
|---|---|---|
| 1 | Region structure, \|AZ(n)\| = 2n(n+1), \|W\|=\|Bl\|=n(n+1) | VERIFIED |
| 2 | Flatness of the signing on bounded faces | consistent, needs write-up |
| 3 | A(n) = \|det B_n\| (Kasteleyn) | must be restated with the SIGNED matrix |
| 4a | Tensor structure of B_n | VERIFIED (proof above + n<=5 check) |
| 4b | SNF(B_n) = (1^{n^2}, 2,4,...,2^n) | CONJECTURE (n<=5) |
| 4c | Ring/Schur reduction | VERIFIED reduction |
| 4  | \|det B_n\| = 2^n \|det B_{n-1}\| | **OPEN** |

## Next concrete step

Two live options, both now sharply posed:

1. **Prove Lemma 4b (SNF).** If SNF(B_n) = (1^{n^2}, 2,4,...,2^n) then
   |det B_n| = 2^{n(n+1)/2} directly and Lemma 4 is not needed at all. The
   clean shape of the answer (n^2 ones, then 2,4,...,2^n) suggests an explicit
   unimodular elimination; the tensor form of Lemma 4a is the natural input.
2. **Prove det(Schur_n) = (-1)^n 2^n.** Use Lemma 4a to write the ring blocks
   in (a,c)/(b,d) coordinates; the ring is a thin shell, so Q and P should be
   low-rank and the 2n x 2n Schur complement should collapse.

Option 1 is preferable: it removes the recursion entirely.
