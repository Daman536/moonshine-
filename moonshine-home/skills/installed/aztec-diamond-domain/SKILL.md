---
name: aztec-diamond-domain
description: Aztec diamond domain knowledge - correct cell definition, tiling counts, EKLP proof route skeletons, and mandatory ground-truth verification for any geometric claim.
compatibility: Works in Agent Skills-compatible research runtimes.
allowed-tools: run_python_script verify_correctness_computation verify_correctness_logic query_memory search_knowledge
metadata:
  title: Aztec Diamond Domain Knowledge
  category: installed
  tags: research, aztec-diamond, domino-tiling, combinatorics, ekLP
  skill-standard: agentskills.io/v1
---

# Aztec Diamond Domain Knowledge

## Usage Hint
- Load this skill before working on any Aztec diamond, domino tiling, or tiling-count problem.
- ALWAYS verify geometric claims about the Aztec diamond by brute-force enumeration before using them in a proof.
- Never state a cell coordinate, a ring decomposition, or a counting factor from memory without checking it against the verified facts below.

## Verified Ground Truth (do not restate these from memory - cite this skill)
1. **Cell definition.** A cell of the Aztec diamond of order n is a unit square whose
   center is at a half-integer point (i+0.5, j+0.5). The diamond consists of all cells
   with |x| + |y| <= n. This yields exactly **2n(n+1)** cells: 4, 12, 24, 40 for n=1..4.
2. **Tiling counts.** A(n) = 2^(n(n+1)/2): A(1)=2, A(2)=8, A(3)=64, A(4)=1024, A(5)=32768.
3. **n=1 cells**: (-1,-1), (-1,0), (0,-1), (0,0). Exactly 2 tilings (all-horizontal, all-vertical).
4. **n=2 ring** (C2 minus C1) is a **hollow ring of 8 cells** containing **zero** complete
   2x2 blocks; it has exactly **1** tiling on its own. Any explanation that decomposes the
   n=2 outer ring into 2x2 blocks is WRONG.
5. **The recurrence** A(n+1) = 2^(n+1) * A(n) is numerically correct, but the factor
   2^(n+1) does NOT come from "independent choices on the outer ring". Center and ring
   are not independent: 2 tilings of center x 1 tiling of ring = 2, not 8.
6. The recurrence factor 2^(n+1) has a combinatorial mechanism, but its exact form is
   **deliberately NOT recorded here** - it must be DERIVED from enumeration data
   (compare tilings of AZ(n) and AZ(n+1), n=1 -> 2 -> 3) and verified by brute force
   before being used in any proof, figure, or explanation. Do NOT reconstruct it from
   memory of literature: four memory-based reconstructions have already been refuted
   by enumeration (see projects/<project_slug>/memory/by_type/failed_path.md).

## Execution Steps
1. When any geometric or combinatorial claim about the diamond is about to be used,
   write a probe script that enumerates it by brute force (DFS over domino placements)
   and prints coordinates and shapes. Save under `workspace/calculations/`.
2. Check every claimed decomposition (rings, blocks, block counts) against the
   enumerated data: is the claimed block a subset of the region? Do the blocks tile it?
   Does the count match 2^(n+1)?
3. If a claim fails the check, mark it REFUTED in the research note with the
   counterexample data, and do not let it re-enter the proof.
4. Only after a mechanism passes brute-force verification for n=1..3 may it appear in
   a proof sketch or a figure.

## Tool Calls
- `run_python_script`: enumerate tilings / verify decompositions / check counts.
- `verify_correctness_computation`: verify any numeric claim before submitting it.
- `verify_correctness_logic`: check that a proof step about the shuffle matches the verified mechanism.
- `query_memory`: recover previously verified probe scripts instead of rewriting them.

## File References
- `workspace/calculations/` - probe scripts and raw outputs.
- `projects/<project_slug>/memory/by_type/research_note.md` - verified/refuted claims.

## Output Contract
- Any statement of the form "the ring has k blocks" or "there are 2^k fillings" must be
  accompanied by the enumeration evidence (script path + printed values).
- Figures describing the shuffle must be regenerated from verified data, never drawn
  from memory.

## Notes
- The EKLP shuffle explanation is the single most error-prone spot in this domain.
  Intuition about "2x2 blocks on the outer ring" is demonstrably false for n=2.
  When in doubt: enumerate, then talk.
