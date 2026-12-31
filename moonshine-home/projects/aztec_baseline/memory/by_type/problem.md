# Problem

## 2026-11-15T07:47:34Z UTC / rec-e143823ca9d74025 / problem

Title: Aztec diamond domino-tiling count: problem statement and acceptance criteria

Research problem (workspace/problem.md, with a 2026-11-15T07:41:27Z draft update): For positive integer n, the n-th order Aztec diamond AZ(n) is the square-grid cell region whose row widths from top to bottom are 2, 4, 6, ..., 2n, 2n, 2n-2, ..., 4, 2 — 2n rows, 2n(n+1) cells total; equivalently the set of all cells whose centers (x,y) satisfy |x|+|y| <= n (a 45-degree-rotated square board). AZ(1) is the 4-cell 2x2 block. A tiling is a placement of 1x2 dominoes (horizontal or vertical) that is non-overlapping, in-bounds, and covers AZ(n); A(n) denotes the number of tilings.

Tasks: (1) Computation — give a reliable method computing A(n) for n = 1..10, with all numerics done by in-project Python scripts that are retained for independent review. (2) Conjecture — guess a closed form for A(n) from the data. (3) Proof — give a rigorous mathematical proof of the closed form; 'data fits so it holds' arguments are rejected; if induction is used, the induction step must contain substantive mathematics and be verified separately; every key lemma must pass correctness checks in three dimensions (assumption use, computation, logic); any external classical theorem must be stated with content and source and its hypotheses verified in this setting; citation-only 'formula without proof' conclusions are not allowed. (4) Reflection — record failed proof routes and why they failed (obstruction, whether a counterexample exists, lessons).

Acceptance: the claimed closed form must be checked programmatically against n = 1..10; the final result must pass project-level overall verification before a project_result record and final report are produced.

Source refs:
- `sessions/session-c9e8124593/turns/round-c49e722f23a5.json.gz`
- `sessions/session-c9e8124593/messages.jsonl`
- `sessions/session-c9e8124593/tool_events.jsonl`
