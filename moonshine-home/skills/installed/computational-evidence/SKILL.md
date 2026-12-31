---
name: computational-evidence
description: Anchor every counting formula and conjecture to independently computed data before using it in reasoning or verification.
compatibility: Works in Agent Skills-compatible research runtimes.
allowed-tools: run_python_script install_python_package verify_correctness_computation query_memory
metadata:
  title: Computational Evidence Anchoring
  category: installed
  tags: research, computation, evidence, conjecture
  skill-standard: agentskills.io/v1
---

# Computational Evidence Anchoring

## Usage Hint
- Use this skill whenever a conjecture involves counting, enumeration, sequences, or a closed form.
- Use it before stating a conjecture as credible, and again before passing any numeric claim to verification.
- Never trust mentally computed values for any but the tiniest cases.

## Summary
- Every quantitative claim must be backed by a runnable script whose output is archived in the project workspace.
- A conjecture record should cite the script path and the computed values it matches.
- If a computed value contradicts a claim, the claim must be corrected or recorded as a failed path before proceeding.

## Execution Steps
1. Before proposing any counting formula or numeric conjecture, write a small, self-contained Python script that computes the relevant quantities by direct, assumption-free enumeration (for example, DFS over placements, brute force over small instances).
2. Run it with `run_python_script` for the smallest meaningful range (for a two-parameter family, at least the first ten small cases) and save the script and its output under `workspace/calculations/`.
3. Compare the computed values against the proposed formula case by case. Record the comparison table in the research note.
4. If mismatch appears, fix the formula or the script; re-run; if a claim cannot be repaired, record the claim as refuted with the counterexample values.
5. When submitting the final result for verification, include a computation-reproduction note: which script, which range, and the expected output.

## Tool Calls
- `run_python_script`: compute and archive the enumeration data.
- `install_python_package`: only if a needed package is missing.
- `verify_correctness_computation`: verify the nontrivial computations underlying the claim.
- `query_memory`: recover previously archived calculation scripts before rewriting them.

## File References
- `workspace/calculations/` — scripts and their outputs.
- `projects/<project_slug>/memory/by_type/research_note.md` — conjecture records citing the data.

## Output Contract
- A conjecture is presented together with: the script path, the computed values, and a per-case match statement.
- Files with the raw outputs stay in the project so a reviewer can re-run them independently.

## Notes
- "The formula fits the data" is evidence for the conjecture only; it is never a proof. Use this skill to separate evidence gathering from proof construction.
