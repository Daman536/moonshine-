"""Pin down the correct shift in the falling-factorial expansion.

Test three candidate formulas against the two defining properties
  (A) S(x) - S(x-1) = x^p identically
  (B) S(0) = 0
and against the power-sum values S(n) = sum_{k=1}^n k^p.
"""
import sympy as sp

x = sp.symbols('x')


def falling(y, m):
    r = sp.Integer(1)
    for i in range(m):
        r *= (y - i)
    return r


def st(p, j):
    return sp.Integer(sp.functions.combinatorial.numbers.stirling(p, j, 2))


cands = {
    "A: (x+1)^fall": lambda p: sum(st(p, j) * falling(x + 1, j + 1) / (j + 1) for j in range(p + 1)),
    "B: x^fall":     lambda p: sum(st(p, j) * falling(x, j + 1) / (j + 1) for j in range(p + 1)),
    "C: (x+1)^fall, j from 1": lambda p: sum(st(p, j) * falling(x + 1, j + 1) / (j + 1) for j in range(1, p + 1)),
}

for name, f in cands.items():
    print("==", name)
    for p in range(0, 6):
        S = sp.expand(f(p))
        delta = sp.expand(S - S.subs(x, x - 1) - x**p)
        at0 = sp.simplify(S.subs(x, 0))
        vals = all(sp.simplify(S.subs(x, n) - sum(k**p for k in range(1, n + 1))) == 0
                   for n in range(0, 10))
        print(f"  p={p}: Delta-id={delta == 0}, S(0)={at0}, powersums={vals}, S={sp.factor(S)}")
