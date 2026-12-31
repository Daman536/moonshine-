<!--
{
  "id": "conclusion-71ab3d5d95",
  "project_slug": "aztec_improved",
  "status": "verified",
  "source_type": "research_log",
  "source_ref": "sessions/session-227338b551/turns/round-92bb2fc8c474.json.gz,sessions/session-227338b551/messages.jsonl,sessions/session-227338b551/tool_events.jsonl",
  "created_at": "2026-11-18T16:04:49Z",
  "tags": [
    "research-log",
    "verified-conclusion"
  ]
}
-->
# Lemma 1 region structure of AZ(n) verified

## Statement
Statement: AZ(n) = {(i,j) in Z^2 : |2i+1| + |2j+1| <= 2n}; W = {i+j even}, B = {i+j odd}. Then (a) |AZ(n)| = 2n(n+1); (b) the nonempty rows are exactly j = -n,...,n-1, so there are 2n rows; (c) row widths from j=-n to n-1 are 2,4,...,2n,2n,...,4,2; (d) |W| = |B| = n(n+1). Proof idea: row j is nonempty iff |2j+1| <= 2n-1 (necessity from |2i+1| >= 1; sufficiency by i=0); row width is m_j+1 = 2n - |2j+1| + 1; summing over j by symmetry gives 2n(n+1); each row has even length m_j+1 with endpoints of opposite parity, hence equally many even and odd i, so colours balance. Verification evidence: workspace/lemma1_verified.md records passing verify_correctness_logic (3/3 reviewers, 0 errors) and verify_correctness_computation (3/3 reviewers, 0 errors) on 2026-11-17, closing nine prior failed audits; numerical cross-check lemma1_final.py n=1..12. This is a reusable verified structural lemma.

## Proof Sketch
(none)
