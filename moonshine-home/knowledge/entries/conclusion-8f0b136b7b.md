<!--
{
  "id": "conclusion-8f0b136b7b",
  "project_slug": "aztec_improved",
  "status": "verified",
  "source_type": "research_log",
  "source_ref": "sessions/session-7fdf5e19c6/turns/round-de73d96aac71.json.gz,sessions/session-7fdf5e19c6/messages.jsonl,sessions/session-7fdf5e19c6/tool_events.jsonl",
  "created_at": "2026-11-17T16:38:37Z",
  "tags": [
    "research-log",
    "verified-conclusion"
  ]
}
-->
# Lemma 3 (corrected): the stated signing is a valid Pfaffian orientation of the Aztec diamond graph, so |det B_n| = A(n)

## Statement
Statement. Let G_n be the Aztec diamond grid graph and B_n its signed biadjacency matrix with bipartition by parity of i+j, where horizontal edges (i,j)-(i,j+1) receive sign +1 if (i+j) is even and -1 if (i+j) is odd, and vertical edges (i,j)-(i+1,j) receive sign +1 always. Then:

(a) every bounded face of G_n has an even number of -1 signs on its boundary (verified for n <= 8: face counts 1, 6, 15, 29, 46, 63, 83, 106 with zero odd-sign faces at every n);
(b) hence the signing is a valid Pfaffian (Kasteleyn) orientation, so |det B_n| = Pf(K_n) = A(n), the number of domino tilings of AZ(n);
(c) numerically |det B_n| = 2^{n(n+1)/2} for n = 1..8.

Evidence: signed_kasteleyn.py 8, returncode 0, panels (A)-(D) as reported; the odd-cycle condition was checked face-by-face rather than assumed. Scope: (a) and (c) are verified only for n <= 8; (b) is the standard Pfaffian-orientation criterion applied to the verified sign condition, and the general-n validity of the sign condition is not proved here, only checked to n = 8. The unsigned matrix is singular (det = 0 for n = 1..8), so the signing is essential.

## Proof Sketch
(none)
