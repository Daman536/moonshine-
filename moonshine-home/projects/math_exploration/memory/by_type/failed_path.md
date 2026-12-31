# Failed Path

## 2026-10-23T06:12:59Z UTC / rec-6f25d922290e7151 / failed_path

Title: Failed route: repairing the main theorem by shifting the falling-factorial argument

Goal: obtain a correct closed form for the antidifference S_p with S_p(0)=0 and Delta S_p = x^p, replacing the refuted binomial-basis expansion. Method tried: keep the falling-factorial antidifference structure sum_j S(p,j) y^{underline{j+1}}/(j+1) and vary the argument y among x, x+1, and a j>=1 truncation at x+1.

Obstruction: all variants pass only at p=0 or p=1. Candidate (x+1)^{underline{j+1}} fails for p>=2 with the signature S_p(0)=1 (it computes a shifted sum including the k=0 term), candidate x^{underline{j+1}} fails at p=1 already (gives x(x-1)/2, summing k=0..n-1), and the j>=1 truncation gives S_0=0. The isolation run showed the underlying Stirling expansion x^p = sum_j S(p,j) x^{underline j} was failing as coded for p>=2 (residual x-1 at p=2), so the assembly of the right-hand side, not merely the shift, is defective.

Lesson: the correct expansion must be rebuilt from the verified primitives Delta x^{underline m} = m(x-1)^{underline m-1} and Delta (x+1)^{underline m} = m x^{underline m-1} together with a correctly coded Stirling expansion of x^p in the falling-factorial basis, with the p=2 index convention checked first. The false identity Delta (x+1)^{underline m} = m(x+1)^{underline m-1} must not be used.

Source refs:
- `sessions/session-65ad66e1be/turns/round-885e8b2316b5.json.gz`
- `sessions/session-65ad66e1be/messages.jsonl`
- `sessions/session-65ad66e1be/tool_events.jsonl`
