"""Verify the corrected main theorem for power sums.

Claim: for each p >= 0 there is a unique S_p in Q[x] with S_p(0)=0 and
S_p(x) - S_p(x-1) = x^p identically, and it equals
    S_p(x) = sum_{j=0}^{p} S(p,j) * (x+1)^{underline{j+1}} / (j+1)
where S(p,j) are Stirling numbers of the second kind and
y^{underline m} = y(y-1)...(y-m+1).  Consequently S_p(n) = sum_{k=1}^n k^p.
"""
import sympy as sp

x = sp.symbols('x')


def falling(y, m):
    r = sp.Integer(1)
    for i in range(m):
        r *= (y - i)
    return r


def S_p(p):
    return sp.expand(sum(sp.Integer(sp.functions.combinatorial.numbers.stirling(p, j, 2))
                         * falling(x + 1, j + 1) / (j + 1)
                         for j in range(p + 1)))


ok = True
for p in range(0, 9):
    Sp = S_p(p)
    # (1) Delta identity
    delta = sp.expand(Sp - Sp.subs(x, x - 1) - x**p)
    # (2) S_p(0) = 0
    at0 = sp.simplify(Sp.subs(x, 0))
    # (3) degree and leading coefficient
    poly = sp.Poly(Sp, x)
    deg = poly.degree()
    lead = sp.nsimplify(poly.LC())
    # (4) power-sum values
    vals_ok = all(sp.simplify(Sp.subs(x, n) - sum(k**p for k in range(1, n + 1))) == 0
                  for n in range(0, 13))
    # (5) S_p(-1) = 0 for p >= 1
    at_minus1 = sp.simplify(Sp.subs(x, -1))
    print(f"p={p}: Delta-id={delta == 0}, S(0)={at0}, deg={deg}, "
          f"lead={lead}, powersums={vals_ok}, S(-1)={at_minus1}")
    ok &= (delta == 0) and (at0 == 0) and (deg == p + 1) \
        and (lead == sp.Rational(1, p + 1)) and vals_ok
    if p >= 1:
        ok &= (at_minus1 == 0)

print("ALL CHECKS PASS:", ok)

# (6) uniqueness: Delta D = 0 with deg D <= 5 forces D constant
c = sp.symbols('c0:6')
D = sum(c[i] * x**i for i in range(6))
sols = sp.solve(sp.Poly(sp.expand(D - D.subs(x, x - 1)), x).all_coeffs(),
                c[1:], dict=True)
print("Delta D = 0 solutions (deg<=5):", sols)

# (7) closed forms for p = 1,2,3
for p in (1, 2, 3):
    print(f"p={p}: S_p =", sp.factor(S_p(p)))
