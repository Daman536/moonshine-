# Counterexample

## 2026-10-23T06:11:27Z UTC / rec-267ee8abe423088f / counterexample

Title: Refutation of the claim S_p(-1)=0 for all p: p=0 gives S_0(-1)=-1

The conjectured property 'S_p(-1)=0 for all p >= 0' is false. For p=0 the polynomial is S_0(x)=x, so S_0(-1)=-1 != 0. The corrected statement is that S_p(-1)=0 holds only for p >= 1, equivalently S_p has x(x+1) as a factor for p >= 1. This boundary case must be built into the theorem statement. The refutation was produced by the partial sympy run of experiments/check_binomial_basis.py.

Source refs:
- `sessions/session-65ad66e1be/turns/round-8e7b6db2c23b.json.gz`
- `sessions/session-65ad66e1be/messages.jsonl`
- `sessions/session-65ad66e1be/tool_events.jsonl`

## 2026-10-23T06:12:11Z UTC / rec-4fd2e351dcc78fd4 / counterexample

Title: Refutation of the binomial-basis expansion S_p(x) = sum_j j! S(p+1,j) C(x,j): p=1 gives x^2

The expansion stated in workspace/problem.md, S_p(x) = sum_{j=1}^{p+1} j! S(p+1,j) C(x,j), is false. Mechanism: Delta C(x,j) = C(x,j-1), so Delta[j! S(p+1,j) C(x,j)] = j! S(p+1,j) C(x,j-1); reindexing i = j-1 gives coefficient i!(i+1) S(p+1,i+1) on C(x,i), whereas x^p = sum_i S(p,i) C(x,i) requires coefficient S(p,i). The needed relation (i+1)! S(p+1,i+1) = S(p,i) fails in general. Explicit case p=1: the formula gives S_1(x) = 1!*S(2,1)*C(x,1) + 2!*S(2,2)*C(x,2) = x + (x^2 - x) = x^2, but Delta x^2 = 2x - 1 != x, and x^2 != x(x+1)/2. The script's check (7) independently reported the binomial form unequal to the falling-factorial form for all p>=1. The correct expansion is the falling-factorial one S_p(x) = sum_{j=0}^{p} S(p,j) x^{underline{j+1}}/(j+1), since Delta x^{underline{j+1}} = (j+1) x^{underline j}.

Source refs:
- `sessions/session-65ad66e1be/turns/round-745a3964ce52.json.gz`
- `sessions/session-65ad66e1be/messages.jsonl`
- `sessions/session-65ad66e1be/tool_events.jsonl`
