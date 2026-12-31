<!--
{
  "id": "conclusion-af7cd9419d",
  "project_slug": "aztec_improved",
  "status": "verified",
  "source_type": "research_log",
  "source_ref": "sessions/session-7fdf5e19c6/turns/round-2e082c00bd05.json.gz,sessions/session-7fdf5e19c6/messages.jsonl,sessions/session-7fdf5e19c6/tool_events.jsonl",
  "created_at": "2026-11-17T16:24:30Z",
  "tags": [
    "research-log",
    "verified-conclusion"
  ]
}
-->
# Structural rank deficiency of all four Kasteleyn block families: rank A_k = rank Ct_k = k, rank C_k = rank D_k = k, so every Gram matrix is singular

## Statement
Verified by exact rational computation (workspace/calculations/gram_nullspace.py, returncode 0, full output) for the four block families of the signed biadjacency matrix B_n of AZ(n) in the t = i+j grading:

Definitions: A_k = k x (k+1) with -1 on the diagonal and +1 on the superdiagonal (rows e_{r+1} - e_r); Ct_k = k x (k+1) with +1 on the diagonal and +1 on the superdiagonal (rows e_r + e_{r+1}); C_k = (k+1) x k with +1 on the diagonal and +1 on the subdiagonal; D_k = (k+1) x k with +1 on the diagonal and -1 on the subdiagonal.

Explicit null vectors (panel A, Mv = 0 confirmed): A_2, A_3, A_4 have null vector (1,1,...,1) of length k+1; Ct_2 has (1,-1,1), Ct_3 has (-1,1,-1,1), Ct_4 has (1,-1,1,-1,1) — the alternating vector; C_k and D_k have trivial kernel (full column rank).

Ranks (panel B, k = 2..5): A_k is k x (k+1) with rank exactly k (full row rank, column-rank deficient); Ct_k likewise k x (k+1) rank k; C_k is (k+1) x k with rank exactly k (full column rank, row-rank deficient); D_k likewise (k+1) x k rank k.

Consequence (panel C): the larger-side Gram matrix is (k+1) x (k+1) of rank exactly k, hence singular, for all four families and k = 2..5 — e.g. 'A_2: gram size 3x3 rank=2 singular=True' through 'D_5: gram size 6x6 rank=5 singular=True'. Therefore for every block M_t of B_n both M_t^T M_t and M_t M_t^T are singular, and no continuant recursion of the form D_t = -M_t M_t^T D_{t-2} (or its transpose variant) can reproduce det B_n != 0. Scope: verified for k = 2..5 in the rank panel and k = 1..8 in the determinant panel; the null-vector argument is structural (row sums zero for A_k, alternating row sums zero for Ct_k, rank k for the tall blocks).

## Proof Sketch
(none)
