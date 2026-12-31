# Project Rules: Aztec Diamond Tiling Count

## Problem Reference
- The formal problem statement lives in `workspace/problem.md`. Read it with `read_runtime_file` before starting research.

## Hard Rules

1. **Computational anchoring**: any claimed value of A(n) or any closed form must be backed by a Python script under `workspace/calculations/`, runnable with `run_python_script`, whose output is archived. Mental arithmetic is not acceptable evidence for n >= 3.

1b. **Geometric ground truth**: any claim about diamond geometry (cell coordinates, ring/block decompositions, the domino-shuffling mechanism, "2x2 block" counts) must be brute-force verified for n=1..3 before use. Known-refuted claims must not re-enter the proof: "the n=2 outer ring splits into 2x2 blocks"; "center tiling and ring tiling are independent" (2 x 1 = 2 != 8). Use the `aztec-diamond-domain` skill as the source of verified facts.

2. **Proof structure**: the final theorem must be proven through a numbered lemma sequence (Lemma 1..k), each lemma individually verified via `verify_correctness_logic` (plus assumption/computation checks where relevant) before being used by later lemmas.

3. **Forbidden pseudo-proofs** (each must be recorded as a failed path when detected):
   - data-fit induction (formula matches data, therefore proved);
   - empty induction (induction step without substantive construction/estimate/bijection);
   - unguarded citation of a classical theorem without stating it, sourcing it, and verifying its hypotheses here;
   - hand-waving a hard step as "standard" or "routine".

4. **External theorems**: when using Kasteleyn's theorem, Pfaffian/Hafnite identities, or any matching-theory result, first verify its preconditions on the object at hand (e.g., the relevant graph is planar; an explicit edge orientation satisfies the odd-cycle sign condition) with a verification call, and state the theorem completely in the write-up.

4b. **Matrix invariants**: any determinant, Smith normal form, or Schur-complement identity in a lemma must be computed exactly with sympy for the first several n, with a per-case match table archived under `workspace/calculations/` (the `matrix-invariant-computation` skill). Floating-point agreement is not evidence.

5. **Final gate**: the project-level result stands only after `verify_overall(scope="final")` passes. Until then, partial results are `verified_conclusion` records, never `project_result`.

6. **Honest negative outcomes**: if every proof route fails, the correct ending is a consolidated partial result (verified lemmas + precisely stated open step), not an unverified claim of success.
