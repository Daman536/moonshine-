---
name: matrix-invariant-computation
description: Rigorous symbolic computation of matrix invariants (determinant, Smith normal form, Schur complements) with sympy, always paired with a small-n numeric cross-check.
compatibility: Works in Agent Skills-compatible research runtimes.
allowed-tools: run_python_script install_python_package verify_correctness_computation query_memory
metadata:
  title: Matrix Invariant Computation
  category: installed
  tags: research, linear-algebra, determinant, smith-normal-form, sympy
  skill-standard: agentskills.io/v1
---

# Matrix Invariant Computation

## Usage Hint
- Load this skill whenever a proof step involves determinants, Smith normal form (SNF),
  Schur complements, Kronecker/tensor products, or exact integer matrix factorizations.
- Use it both to DISCOVER a pattern (small-n numeric data) and to VERIFY a symbolic claim.

## Summary
- Determinants and SNFs of integer matrices must be computed exactly with sympy
  (`sympy.Matrix.det()`, `sympy.matrices.normalforms.smith_decomposition`), never with
  floating point.
- Every symbolic identity (e.g. `det(Schur) = (-1)^n * 2^n`, `det(A tensor B) = det(A)^m * det(B)^k`)
  must be checked symbolically for the first several n AND numerically for at least the
  same range before it may be cited in a proof.
- A claimed SNF like `(1^(n^2), 2, 4, ..., 2^n)` is a conjecture until verified for
  every small n in range by exact computation.

## Execution Steps
1. Build the matrix family with an explicit, self-contained construction function
   (integer entries, sympy `Matrix` or `ZZ` domain).
2. For each small n (at least n=1..7 or until runtime becomes prohibitive):
   a. compute the determinant exactly,
   b. compute the Smith normal form and record the invariant factors,
   c. if the claim involves a Schur complement or block recursion, compute both sides
      of the claimed identity separately and compare.
3. Save the script and the full output table under `workspace/calculations/`.
4. Present the claim as: identity, verification range, per-case match table, and any
   mismatch (which marks the claim refuted, not "almost true").
5. When submitting for verification, cite the script path and the exact expected output.

## Tool Calls
- `run_python_script`: exact symbolic computations and cross-checks.
- `install_python_package`: only if sympy is missing.
- `verify_correctness_computation`: verify nontrivial determinant/SNF computations.
- `query_memory`: recover earlier computation scripts before rewriting them.

## File References
- `workspace/calculations/` - computation scripts and output tables.
- `projects/<project_slug>/memory/by_type/research_note.md` - verified identities with ranges.

## Output Contract
- A matrix invariant claim is complete only with: construction function, verification
  range, per-case data, and the tool used for exact computation.
- Floating-point results are never acceptable as evidence for an integer identity.

## Notes
- Common pitfalls to guard against: sign conventions in Schur complements
  (`det(A - B D^-1 C)` vs `det(A) det(D - C A^-1 B)`), transpose/dual-orientation
  sign errors, and forgetting that SNF invariant factors are only defined up to units
  for zero entries.
