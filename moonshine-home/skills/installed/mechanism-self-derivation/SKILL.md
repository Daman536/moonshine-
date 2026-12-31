---
name: mechanism-self-derivation
description: Methodology skill for deriving a combinatorial mechanism (e.g. a bijection between tiling sets of AZ(n) and AZ(n+1)) purely from enumeration data. Supplies the derivation protocol, verification gates, and refuted-hypothesis discipline. Deliberately contains NO answer.
compatibility: Works in Agent Skills-compatible research runtimes.
allowed-tools: run_python_script verify_correctness_computation verify_correctness_logic query_memory search_knowledge
metadata:
  title: Mechanism Self-Derivation Protocol
  category: installed
  tags: research, methodology, enumeration, bijection, aztec-diamond
  skill-standard: agentskills.io/v1
---

# Mechanism Self-Derivation Protocol

## Usage Hint
- Load this skill when you must DERIVE a mechanism (a map, a bijection, a recursion step)
  from data instead of citing or recalling one. It tells you HOW to work; it never tells
  you WHAT the mechanism is.
- Hard rule: the mechanism must be discoverable from enumeration evidence you produce
  yourself. A recalled definition from literature is NOT acceptable evidence (see
  `aztec-diamond-domain` skill: four memory-based reconstructions were refuted).

## The Derivation Protocol

### Step 1 — Build the raw data tables yourself
1. Write a DFS/DP enumerator for domino tilings of AZ(n) (n = 1, 2, 3). Output every
   tiling as a list of dominoes (pairs of cell coordinates). Archive under
   `workspace/calculations/` and print the full lists.
2. Cross-check counts: |Til(AZ(1))| = 2, |Til(AZ(2))| = 8, |Til(AZ(3))| = 64
   (per the `aztec-diamond-domain` skill).
3. Also enumerate per-tiling features: orientation histogram, domino positions near the
   boundary, 2x2-block occurrences inside each tiling.

### Step 2 — State what the target map must satisfy (before guessing it)
A candidate map M: Til(AZ(n)) -> Til(AZ(n+1)) is acceptable only if for EVERY tiling T:
- (a) M(T) is a valid tiling of AZ(n+1) (all its dominoes inside the region);
- (b) M is injective (distinct tilings give distinct images);
- (c) the global count works: a surjective M would need |Til(AZ(n+1))| / |Til(AZ(n))|
  = 2^(n+1) preimages per image on average - so either the map is one-to-many with a
  2^(n+1)-way choice, or the construction composes a deterministic part with free bits.
Write these acceptance criteria into the probe script as assertions.

### Step 3 — Hypothesize local rules from data, not memory
1. Compare tilings of AZ(n) and AZ(n+1) cell by cell: which dominoes of T could map to
   which dominoes of a candidate image? Print candidate correspondences.
2. Formulate the SMALLEST hypothesis first: a per-domino displacement rule keyed only by
   data available locally (position, orientation, the checkerboard colour of its cells,
   membership in a detectable substructure).
3. Test the hypothesis EXHAUSTIVELY: run it on all tilings for n = 1, then n = 2, then
   n = 3. Record which tilings fail and WHY (image out of region? collision? holes?
   hole geometry untileable?). Failure classes are data - classify them.

### Step 4 — Iterate with failure taxonomy
- Keep a table: hypothesis id -> failure class -> smallest counterexample tiling.
- Refuted families (already established in this project, do NOT retry without a new
  twist; see failed_path.md for details): pure parallel slide (all dominoes one vector);
  per-domino slide tables keyed by (orientation, quadrant) on the checkerboard coloring
  (exhausted at n=1, 4096 tables, zero survivors); stuck-pair continuation with
  velocity doubling (fails at n=4); perpendicular swap even under the relaxed criterion
  "holes admit exactly 2^(n+1) tilings" (fails already at n=1: some holes admit 5).
- When a family dies, try structurally DIFFERENT hypotheses: rules acting on substructures
  (whole regions, matched pairs, boundary layers), multi-step procedures, or rules whose
  intermediate state is not a tiling (gaps allowed mid-process, resolved at the end).
  A rule may pass through non-tiling configurations - only the END result must be a tiling.

### Step 5 — Verification gate (mandatory, per project rules)
A candidate mechanism counts as established ONLY after:
1. Exhaustive brute force: the induced map (including any free-bit choices) yields a
   bijection between Til(AZ(n)) and Til(AZ(n+1)) for n = 1, 2, 3 - every image valid,
   every target tiling hit exactly 2^(n+1) times (or once, depending on the map's shape).
2. `verify_correctness_computation` on the enumeration script.
3. `verify_correctness_logic` on the stated mechanism + why it works in general.
Only then may the mechanism appear in a proof, a figure, or a slide.

## Anti-Patterns (hard prohibitions)
- Do NOT reconstruct the mechanism from remembered literature. Do not fetch the answer
  from papers/web: the experiment requires self-derivation; literature lookup of the
  mechanism is out of scope.
- Do NOT accept a rule that works "for most tilings". It must work for ALL tilings at
  n = 1..3, and the general-n argument must be stated.
- Do NOT test only the tilings you can picture mentally. The enumerator output is the
  ground truth; run the rule on the full list.
- Do NOT report a mechanism whose verification used fabricated tool output. Every number
  must come from a persisted script run (see workspace/session_correction.md for why).

## Tool Calls
- `run_python_script`: enumerations, rule testing, failure classification.
- `verify_correctness_computation`: certify each enumeration and each acceptance panel.
- `verify_correctness_logic`: certify the final mechanism statement.
- `query_memory`: reuse prior enumerators (count_tilings.py, probe outputs) instead of
  rewriting them.

## File References
- `workspace/calculations/` - enumerators, probe scripts, raw outputs.
- `workspace/session_correction.md` - ground-truth re-establishment record.
- `memory/by_type/failed_path.md` - refuted hypotheses with concrete obstructions.
- `moonshine-home/skills/installed/aztec-diamond-domain/SKILL.md` - verified region data.

## Output Contract
- Every mechanism claim ships with: script path, n=1..3 evidence tables, failure taxonomy
  of refuted alternatives, and the general-n argument sketch.
- If after exhausting your hypothesis space no mechanism passes the gate, record the
  failed paths and switch routes (e.g. the algebraic route); a verified partial result
  is acceptable, a pseudo-proof is not.
