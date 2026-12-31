<!--
{
  "id": "conclusion-a9d3148fd8",
  "project_slug": "aztec_improved",
  "status": "verified",
  "source_type": "research_log",
  "source_ref": "sessions/session-8d48d7e0bf/turns/round-9b4e1177f217.json.gz,sessions/session-8d48d7e0bf/messages.jsonl,sessions/session-8d48d7e0bf/tool_events.jsonl",
  "created_at": "2026-11-20T17:39:06Z",
  "tags": [
    "research-log",
    "verified-conclusion"
  ]
}
-->
# Lemma 4a: tensor/diagonal-coordinate structure of B_n (verified)

## Statement
Statement: Let n >= 1, AZ(n) as above, W_n white, Bl_n black. Define A_n = {a in Z : |2a+1| <= n}, C_n = {c in Z : |2c| <= n}, Bs_n = {b in Z : |2b+2| <= n}, D_n = {d in Z : |2d+1| <= n}. Then (i) (a,c) -> (a+c,a-c) is a bijection A_n x C_n -> W_n; (ii) (b,d) -> (b+d+1,b-d) is a bijection Bs_n x D_n -> Bl_n; (iii) |A_n|=|D_n|, |Bs_n|=|C_n|, |A_n|*|C_n|=n(n+1); (iv) B_n[(a+c,a-c),(b+d+1,b-d)] = [b=a][d=c] + [b=a-1][d=c-1] + [b=a-1][d=c] - [b=a][d=c-1]. Proof idea: t=i+j, s=i-j, identity |A+B|+|A-B|=2 max(|A|,|B|) gives AZ(n) iff max(|t+1|,|s|)<=n; white t=2a,s=2c, black t=2b+1,s=2d+1; adjacency via u=a-b, v=c-d, alpha=u+v-1, beta=u-v; |alpha|+|beta|=1 gives (u,v) in {(0,0),(1,0),(0,1),(1,1)}; sign table gives +1,+1,+1,-1 respectively. Verification: verify_correctness_logic passed 2/2 reviewers with 0 errors after repair. Computational corroboration: lemma4_v12_tensor_snf.py panel A n=1..5 and lemma4_v13_gram.py panel B n=1..8. Note the sign does not factor as sigma_A(a,b)*sigma_C(c,d); B_n is a sum of four Kronecker terms.

## Proof Sketch
(none)
