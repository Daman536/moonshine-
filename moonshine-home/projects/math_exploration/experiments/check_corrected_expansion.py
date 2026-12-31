"""Verify the corrected falling-factorial expansion for the discrete antidifference.

Claim (p >= 1):  S_p(x) = sum_{j=1}^{p} S(p,j) * (x+1)^{underline(j+1)} / (j+1)
Claim (p = 0):   S_0(x) = x
where S(p,j) are Stirling numbers of the second kind and
Delta f(x) = f(x) - f(x-1).
"""
import sympy as sp
from sympy.functions.combinatorial.numbers import stirling

x = sp.symbols('x')


def falling(a, m):
    r = sp.Integer(1)
    for i in range(m):
        r *= (a - i)
    return sp.expand(r)


def S2(p, j):
    return sp.Integer(stirling(p, j, kind=2))


def S_p(p):
    if p == 0:
        return sp.expand(x)
    total = sp.Integer(0)
    for j in range(1, p + 1):
        total += S2(p, j) * falling(x + 1, j + 1) / (j + 1)
    return sp.expand(sp.simplify(total))


ok = True
for p in range(0, 9):
    Sp = S_p(p)
    delta = sp.expand(Sp - Sp.subs(x, x - 1) - x**p)
    c1 = (delta == 0)
    c2 = (sp.simplify(Sp.subs(x, 0)) == 0)
    c3 = all(sp.simplify(Sp.subs(x, n) - sum(k**p for k in range(1, n + 1))) == 0
             for n in range(0, 13))
    poly = sp.Poly(Sp, x)
    c4 = (poly.degree() == p + 1) and (sp.simplify(poly.LC() - sp.Rational(1, p + 1)) == 0)
    v = sp.simplify(Sp.subs(x, -1))
    c5 = (v == 0) if p >= 1 else (v == -1)
    print(f"p={p}: Delta-ok={c1} S(0)=0:{c2} powersums={c3} deg/LC={c4} S(-1)={v} ok5={c5}")
    print(f"      S_{p}(x) = {sp.factor(Sp)}")
    ok = ok and c1 and c2 and c3 and c4 and c5

targets = {
    1: x * (x + 1) / 2,
    2: x * (x + 1) * (2 * x + 1) / 6,
    3: x**2 * (x + 1) ** 2 / 4,
}
for p, t in targets.items():
    d = sp.expand(S_p(p) - t)
    print(f"classical p={p}: match={d == 0}")
    ok = ok and (d == 0)

print("ALL CHECKS PASS:", ok)
