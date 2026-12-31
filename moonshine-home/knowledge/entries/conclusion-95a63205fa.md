<!--
{
  "id": "conclusion-95a63205fa",
  "project_slug": "aztec_improved",
  "status": "verified",
  "source_type": "research_log",
  "source_ref": "sessions/session-3f9152b111/turns/round-04514f2076a9.json.gz,sessions/session-3f9152b111/messages.jsonl,sessions/session-3f9152b111/tool_events.jsonl",
  "created_at": "2026-11-20T07:04:24Z",
  "tags": [
    "research-log",
    "verified-conclusion"
  ]
}
-->
# Lemma 1 (region structure of AZ(n)) verified: area, row range, widths, and colour balance

## Statement
From workspace/lemma1_verified.md. Statement: AZ(n) = {(i,j) in Z^2 : |2i+1|+|2j+1| <= 2n}; W = {i+j even}, B = {i+j odd}. Then (a) |AZ(n)| = 2n(n+1); (b) the nonempty rows are exactly j=-n,...,n-1, so there are 2n rows; (c) row widths from j=-n to n-1 are 2,4,...,2n,2n,...,4,2; (d) |W|=|B|=n(n+1). Proof steps: Step 0, row j is nonempty iff |2j+1| <= 2n-1 (necessity from |2i+1|>=1; converse by taking i=0). Step 1, |2j+1| <= 2n-1 iff -n <= j <= n-1, giving 2n rows that partition AZ(n). Step 2, with m_j := 2n - |2j+1| odd and >=1, the cells of row j are integers i with |2i+1| <= m_j iff -(m_j+1)/2 <= i <= (m_j-1)/2; the count is m_j+1 = 2n - |2j+1| + 1. Step 3, summing over j: |2j+1| takes each of 1,3,...,2n-1 exactly twice, so |AZ(n)| = 2 sum_{k=0}^{n-1} (2n-(2k+1)+1) = 2 sum_{k=0}^{n-1} 2(n-k) = 4 n(n+1)/2 = 2n(n+1). Step 4, writing j=-n+r gives widths 2,4,...,2n for r=0,...,n-1 and 2n,2n-2,...,2 for r=n,...,2n-1. Step 5, row j has interval [lo_j,hi_j] with lo_j=-(m_j+1)/2, hi_j=(m_j-1)/2; hi_j-lo_j=m_j is odd, so endpoints have opposite parity; pairing consecutive integers shows the row has equally many even and odd i, hence equally many W- and B-cells; summing gives |W|=|B|=n(n+1). Verification evidence: passed verify_correctness_logic (3/3 reviewers, 0 errors) and verify_correctness_computation (3/3 reviewers, 0 errors) on 2026-11-17, closing nine prior failed audits. Numerical cross-check lemma1_final.py 12 confirms n=1..12, but the proof is independent of that check.

## Proof Sketch
(none)
