<!--
{
  "id": "conclusion-46ccef9b04",
  "project_slug": "aztec_improved",
  "status": "verified",
  "source_type": "research_log",
  "source_ref": "sessions/session-63b7446871/turns/round-3df75c030f3d.json.gz,sessions/session-63b7446871/messages.jsonl,sessions/session-63b7446871/tool_events.jsonl",
  "created_at": "2026-11-18T07:42:16Z",
  "tags": [
    "research-log",
    "verified-conclusion"
  ]
}
-->
# Lemma 1 (region structure of AZ(n)) verified

## Statement
From workspace/lemma1_verified.md: Lemma 1 (region structure) is a verified_conclusion. It passed verify_correctness_logic (3/3 reviewers, 0 errors) and verify_correctness_computation (3/3 reviewers, 0 errors) on 2026-11-17, closing nine prior failed audits. Statement: fix n≥1; AZ(n)={(i,j)∈Z²: |2i+1|+|2j+1|≤2n} (unit cells [i,i+1]×[j,j+1] whose centres satisfy |x|+|y|≤n); W={(i,j)∈AZ(n): i+j even}, B={(i,j)∈AZ(n): i+j odd}. Then (a) |AZ(n)|=2n(n+1); (b) the nonempty rows are exactly j=-n,...,n-1, so there are 2n rows; (c) the row widths from j=-n to n-1 are 2,4,...,2n,2n,...,4,2; (d) |W|=|B|=n(n+1). Proof idea: Step 0 row j is nonempty iff |2j+1|≤2n-1 (necessity |2i+1|≥1; converse i=0). Step 1 gives -n≤j≤n-1 and 2n rows. Step 2 sets m_j=2n-|2j+1| (odd); cells of row j are i with |2i+1|≤m_j iff -(m_j+1)/2≤i≤(m_j-1)/2, count m_j+1=2n-|2j+1|+1. Step 3 sums over j; |2j+1| takes 1,3,...,2n-1 twice, so |AZ(n)|=2∑_{k=0}^{n-1}(2n-(2k+1)+1)=2n(n+1). Step 4 derives the width sequence via j=-n+r. Step 5 colour balance: row interval length m_j+1 is even and endpoints differ by m_j odd, hence opposite parity; pairing consecutive integers gives equally many even and odd i, and since j is fixed colour is determined by i parity, so each row has equal W/B cells; summing gives |W|=|B|=n(n+1). QED. Numerical cross-check lemma1_final.py 12 confirms n=1..12, but the proof is independent.

## Proof Sketch
(none)
