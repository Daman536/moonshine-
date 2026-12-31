# Verified Conclusion

## 2026-11-17T16:24:30Z UTC / rec-e272150f08b9de19 / verified_conclusion

Title: Structural rank deficiency of all four Kasteleyn block families: rank A_k = rank Ct_k = k, rank C_k = rank D_k = k, so every Gram matrix is singular

Verified by exact rational computation (workspace/calculations/gram_nullspace.py, returncode 0, full output) for the four block families of the signed biadjacency matrix B_n of AZ(n) in the t = i+j grading:

Definitions: A_k = k x (k+1) with -1 on the diagonal and +1 on the superdiagonal (rows e_{r+1} - e_r); Ct_k = k x (k+1) with +1 on the diagonal and +1 on the superdiagonal (rows e_r + e_{r+1}); C_k = (k+1) x k with +1 on the diagonal and +1 on the subdiagonal; D_k = (k+1) x k with +1 on the diagonal and -1 on the subdiagonal.

Explicit null vectors (panel A, Mv = 0 confirmed): A_2, A_3, A_4 have null vector (1,1,...,1) of length k+1; Ct_2 has (1,-1,1), Ct_3 has (-1,1,-1,1), Ct_4 has (1,-1,1,-1,1) — the alternating vector; C_k and D_k have trivial kernel (full column rank).

Ranks (panel B, k = 2..5): A_k is k x (k+1) with rank exactly k (full row rank, column-rank deficient); Ct_k likewise k x (k+1) rank k; C_k is (k+1) x k with rank exactly k (full column rank, row-rank deficient); D_k likewise (k+1) x k rank k.

Consequence (panel C): the larger-side Gram matrix is (k+1) x (k+1) of rank exactly k, hence singular, for all four families and k = 2..5 — e.g. 'A_2: gram size 3x3 rank=2 singular=True' through 'D_5: gram size 6x6 rank=5 singular=True'. Therefore for every block M_t of B_n both M_t^T M_t and M_t M_t^T are singular, and no continuant recursion of the form D_t = -M_t M_t^T D_{t-2} (or its transpose variant) can reproduce det B_n != 0. Scope: verified for k = 2..5 in the rank panel and k = 1..8 in the determinant panel; the null-vector argument is structural (row sums zero for A_k, alternating row sums zero for Ct_k, rank k for the tall blocks).

Source refs:
- `sessions/session-7fdf5e19c6/turns/round-2e082c00bd05.json.gz`
- `sessions/session-7fdf5e19c6/messages.jsonl`
- `sessions/session-7fdf5e19c6/tool_events.jsonl`

## 2026-11-17T16:38:37Z UTC / rec-49c8f47501ec994e / verified_conclusion

Title: Lemma 3 (corrected): the stated signing is a valid Pfaffian orientation of the Aztec diamond graph, so |det B_n| = A(n)

Statement. Let G_n be the Aztec diamond grid graph and B_n its signed biadjacency matrix with bipartition by parity of i+j, where horizontal edges (i,j)-(i,j+1) receive sign +1 if (i+j) is even and -1 if (i+j) is odd, and vertical edges (i,j)-(i+1,j) receive sign +1 always. Then:

(a) every bounded face of G_n has an even number of -1 signs on its boundary (verified for n <= 8: face counts 1, 6, 15, 29, 46, 63, 83, 106 with zero odd-sign faces at every n);
(b) hence the signing is a valid Pfaffian (Kasteleyn) orientation, so |det B_n| = Pf(K_n) = A(n), the number of domino tilings of AZ(n);
(c) numerically |det B_n| = 2^{n(n+1)/2} for n = 1..8.

Evidence: signed_kasteleyn.py 8, returncode 0, panels (A)-(D) as reported; the odd-cycle condition was checked face-by-face rather than assumed. Scope: (a) and (c) are verified only for n <= 8; (b) is the standard Pfaffian-orientation criterion applied to the verified sign condition, and the general-n validity of the sign condition is not proved here, only checked to n = 8. The unsigned matrix is singular (det = 0 for n = 1..8), so the signing is essential.

Source refs:
- `sessions/session-7fdf5e19c6/turns/round-de73d96aac71.json.gz`
- `sessions/session-7fdf5e19c6/messages.jsonl`
- `sessions/session-7fdf5e19c6/tool_events.jsonl`

## 2026-11-18T07:42:16Z UTC / rec-a8ac0dcf4afde78a / verified_conclusion

Title: Lemma 1 (region structure of AZ(n)) verified

From workspace/lemma1_verified.md: Lemma 1 (region structure) is a verified_conclusion. It passed verify_correctness_logic (3/3 reviewers, 0 errors) and verify_correctness_computation (3/3 reviewers, 0 errors) on 2026-11-17, closing nine prior failed audits. Statement: fix n≥1; AZ(n)={(i,j)∈Z²: |2i+1|+|2j+1|≤2n} (unit cells [i,i+1]×[j,j+1] whose centres satisfy |x|+|y|≤n); W={(i,j)∈AZ(n): i+j even}, B={(i,j)∈AZ(n): i+j odd}. Then (a) |AZ(n)|=2n(n+1); (b) the nonempty rows are exactly j=-n,...,n-1, so there are 2n rows; (c) the row widths from j=-n to n-1 are 2,4,...,2n,2n,...,4,2; (d) |W|=|B|=n(n+1). Proof idea: Step 0 row j is nonempty iff |2j+1|≤2n-1 (necessity |2i+1|≥1; converse i=0). Step 1 gives -n≤j≤n-1 and 2n rows. Step 2 sets m_j=2n-|2j+1| (odd); cells of row j are i with |2i+1|≤m_j iff -(m_j+1)/2≤i≤(m_j-1)/2, count m_j+1=2n-|2j+1|+1. Step 3 sums over j; |2j+1| takes 1,3,...,2n-1 twice, so |AZ(n)|=2∑_{k=0}^{n-1}(2n-(2k+1)+1)=2n(n+1). Step 4 derives the width sequence via j=-n+r. Step 5 colour balance: row interval length m_j+1 is even and endpoints differ by m_j odd, hence opposite parity; pairing consecutive integers gives equally many even and odd i, and since j is fixed colour is determined by i parity, so each row has equal W/B cells; summing gives |W|=|B|=n(n+1). QED. Numerical cross-check lemma1_final.py 12 confirms n=1..12, but the proof is independent.

Source refs:
- `sessions/session-63b7446871/turns/round-3df75c030f3d.json.gz`
- `sessions/session-63b7446871/messages.jsonl`
- `sessions/session-63b7446871/tool_events.jsonl`

## 2026-11-18T16:04:49Z UTC / rec-04e1438d241d9a53 / verified_conclusion

Title: Lemma 1 region structure of AZ(n) verified

Statement: AZ(n) = {(i,j) in Z^2 : |2i+1| + |2j+1| <= 2n}; W = {i+j even}, B = {i+j odd}. Then (a) |AZ(n)| = 2n(n+1); (b) the nonempty rows are exactly j = -n,...,n-1, so there are 2n rows; (c) row widths from j=-n to n-1 are 2,4,...,2n,2n,...,4,2; (d) |W| = |B| = n(n+1). Proof idea: row j is nonempty iff |2j+1| <= 2n-1 (necessity from |2i+1| >= 1; sufficiency by i=0); row width is m_j+1 = 2n - |2j+1| + 1; summing over j by symmetry gives 2n(n+1); each row has even length m_j+1 with endpoints of opposite parity, hence equally many even and odd i, so colours balance. Verification evidence: workspace/lemma1_verified.md records passing verify_correctness_logic (3/3 reviewers, 0 errors) and verify_correctness_computation (3/3 reviewers, 0 errors) on 2026-11-17, closing nine prior failed audits; numerical cross-check lemma1_final.py n=1..12. This is a reusable verified structural lemma.

Source refs:
- `sessions/session-227338b551/turns/round-92bb2fc8c474.json.gz`
- `sessions/session-227338b551/messages.jsonl`
- `sessions/session-227338b551/tool_events.jsonl`

## 2026-11-20T07:04:24Z UTC / rec-42a6af76f82e9ab8 / verified_conclusion

Title: Lemma 1 (region structure of AZ(n)) verified: area, row range, widths, and colour balance

From workspace/lemma1_verified.md. Statement: AZ(n) = {(i,j) in Z^2 : |2i+1|+|2j+1| <= 2n}; W = {i+j even}, B = {i+j odd}. Then (a) |AZ(n)| = 2n(n+1); (b) the nonempty rows are exactly j=-n,...,n-1, so there are 2n rows; (c) row widths from j=-n to n-1 are 2,4,...,2n,2n,...,4,2; (d) |W|=|B|=n(n+1). Proof steps: Step 0, row j is nonempty iff |2j+1| <= 2n-1 (necessity from |2i+1|>=1; converse by taking i=0). Step 1, |2j+1| <= 2n-1 iff -n <= j <= n-1, giving 2n rows that partition AZ(n). Step 2, with m_j := 2n - |2j+1| odd and >=1, the cells of row j are integers i with |2i+1| <= m_j iff -(m_j+1)/2 <= i <= (m_j-1)/2; the count is m_j+1 = 2n - |2j+1| + 1. Step 3, summing over j: |2j+1| takes each of 1,3,...,2n-1 exactly twice, so |AZ(n)| = 2 sum_{k=0}^{n-1} (2n-(2k+1)+1) = 2 sum_{k=0}^{n-1} 2(n-k) = 4 n(n+1)/2 = 2n(n+1). Step 4, writing j=-n+r gives widths 2,4,...,2n for r=0,...,n-1 and 2n,2n-2,...,2 for r=n,...,2n-1. Step 5, row j has interval [lo_j,hi_j] with lo_j=-(m_j+1)/2, hi_j=(m_j-1)/2; hi_j-lo_j=m_j is odd, so endpoints have opposite parity; pairing consecutive integers shows the row has equally many even and odd i, hence equally many W- and B-cells; summing gives |W|=|B|=n(n+1). Verification evidence: passed verify_correctness_logic (3/3 reviewers, 0 errors) and verify_correctness_computation (3/3 reviewers, 0 errors) on 2026-11-17, closing nine prior failed audits. Numerical cross-check lemma1_final.py 12 confirms n=1..12, but the proof is independent of that check.

Source refs:
- `sessions/session-3f9152b111/turns/round-04514f2076a9.json.gz`
- `sessions/session-3f9152b111/messages.jsonl`
- `sessions/session-3f9152b111/tool_events.jsonl`

## 2026-11-20T17:39:06Z UTC / rec-f24e2d76752fd8a9 / verified_conclusion

Title: Lemma 4a: tensor/diagonal-coordinate structure of B_n (verified)

Statement: Let n >= 1, AZ(n) as above, W_n white, Bl_n black. Define A_n = {a in Z : |2a+1| <= n}, C_n = {c in Z : |2c| <= n}, Bs_n = {b in Z : |2b+2| <= n}, D_n = {d in Z : |2d+1| <= n}. Then (i) (a,c) -> (a+c,a-c) is a bijection A_n x C_n -> W_n; (ii) (b,d) -> (b+d+1,b-d) is a bijection Bs_n x D_n -> Bl_n; (iii) |A_n|=|D_n|, |Bs_n|=|C_n|, |A_n|*|C_n|=n(n+1); (iv) B_n[(a+c,a-c),(b+d+1,b-d)] = [b=a][d=c] + [b=a-1][d=c-1] + [b=a-1][d=c] - [b=a][d=c-1]. Proof idea: t=i+j, s=i-j, identity |A+B|+|A-B|=2 max(|A|,|B|) gives AZ(n) iff max(|t+1|,|s|)<=n; white t=2a,s=2c, black t=2b+1,s=2d+1; adjacency via u=a-b, v=c-d, alpha=u+v-1, beta=u-v; |alpha|+|beta|=1 gives (u,v) in {(0,0),(1,0),(0,1),(1,1)}; sign table gives +1,+1,+1,-1 respectively. Verification: verify_correctness_logic passed 2/2 reviewers with 0 errors after repair. Computational corroboration: lemma4_v12_tensor_snf.py panel A n=1..5 and lemma4_v13_gram.py panel B n=1..8. Note the sign does not factor as sigma_A(a,b)*sigma_C(c,d); B_n is a sum of four Kronecker terms.

Source refs:
- `sessions/session-8d48d7e0bf/turns/round-9b4e1177f217.json.gz`
- `sessions/session-8d48d7e0bf/messages.jsonl`
- `sessions/session-8d48d7e0bf/tool_events.jsonl`
