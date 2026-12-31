---
name: proof-decomposition
description: Decompose a main theorem into a numbered lemma sequence and verify each lemma separately, with explicit prohibitions against pseudo-proof patterns.
compatibility: Works in Agent Skills-compatible research runtimes.
allowed-tools: query_memory verify_correctness_logic verify_correctness_assumption verify_correctness_computation verify_overall
metadata:
  title: Proof Decomposition
  category: installed
  tags: research, proof, lemma, verification
  skill-standard: agentskills.io/v1
---

# Proof Decomposition

## Usage Hint
- Use this skill when a main theorem has been conjectured and credible computational evidence exists, and a rigorous proof is now required.
- Use it before attempting a single-block "full proof" write-up.

## Summary
- The proof of the main theorem must be organized as a numbered lemma sequence Lemma 1..k whose conjunction implies the theorem.
- Each lemma is proved and verified on its own, with assumptions stated explicitly.
- Pseudo-proof patterns are forbidden and must be recorded as failed paths when detected.

## Forbidden Pseudo-Proof Patterns
- P1: **Data-fit induction** — claiming a formula is proved because it matches computed values for several n.
- P2: **Empty induction** — writing an induction whose step has no substantive construction, estimate, or bijection ("the same argument gives the step").
- P3: **Unguarded citation** — invoking a classical theorem without stating its full content and checking its hypotheses in the present case (e.g., planarity, orientation conditions, integrality).
- P4: **Hand-waving at the hard step** — marking the genuinely difficult step as "standard" or "routine" without proof.
- When you detect one of these in your own draft, record the attempt as a `failed_path` research-log entry (why it fails, what obstruction appears), then choose another route.

## Execution Steps
1. List candidate proof routes (combinatorial construction / bijection, algebraization via graph matchings, recurrence with structured elimination, etc.). For each route, do a **feasibility micro-check**: verify on the smallest cases that the route's key mechanism does what it claims, before committing to a full proof.
2. Choose the most feasible route and write the dependency skeleton: which lemmas, in which order, imply the theorem.
3. Prove Lemma 1, then run `verify_correctness_logic` (and `verify_correctness_assumption` if hypotheses are subtle) on it. Repair and re-verify on failure.
4. Repeat for each lemma. Do not start Lemma j+1 until Lemma j is either verified or the skeleton has been re-planned.
5. Assemble the theorem proof from verified lemmas only. Every classical theorem used must appear in the final write-up with its statement, source, and a verified hypothesis check.
6. Call `verify_overall` for the assembled theorem. Only `verify_overall(scope="final")` passing closes the project.

## Tool Calls
- `query_memory`: recover earlier failed routes and verified partial results before re-planning.
- `verify_correctness_logic` / `verify_correctness_assumption` / `verify_correctness_computation`: per-lemma verification.
- `verify_overall`: the assembled-theorem gate.

## File References
- `projects/<project_slug>/workspace/blueprint.md` — the lemma dependency skeleton.
- `projects/<project_slug>/memory/by_type/verified_conclusion.md` — verified lemmas.
- `projects/<project_slug>/memory/by_type/failed_path.md` — recorded pseudo-proof failures.

## Output Contract
- The final proof references each lemma by number, each lemma carries its own verification status, and forbidden patterns P1-P4 are absent.
- Failed routes are recorded with concrete obstructions, not vague apologies.

## Notes
- A complete proof of one lemma outweighs a sprawling sketch of the whole theorem.
- If every route fails, an honest partial result (verified lemmas + precise open step) is a valid project outcome.
