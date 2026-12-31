"""Isolate the S_p assembly bug."""
import sympy as sp

x = sp.symbols('x')


def stirling2_table(nmax):
    S = [[0] * (nmax + 1) for _ in range(nmax + 1)]
    S[0][0] = 1
    for m in range(1, nmax + 1):
        for j in range(1, m + 1):
            S[m][j] = j * S[m - 1][j] + S[m - 1][j - 1]
    return S


S = stirling2_table(9)


def binom_poly(xx, j):
    out = sp.Integer(1)
    for i in range(j):
        out *= (xx - i)
    return sp.expand(out / sp.factorial(j))


# Version A: exactly as in check_binomial_basis.py
def S_p_A(p):
    return sp.expand(sum(sp.factorial(j) * S[p + 1][j] * binom_poly(x, j)
                         for j in range(1, p + 2)))


# Version B: explicit loop accumulation
def S_p_B(p):
    total = sp.Integer(0)
    for j in range(1, p + 2):
        total += sp.factorial(j) * S[p + 1][j] * binom_poly(x, j)
    return sp.expand(total)


for p in range(0, 5):
    print(f"p={p}: A = {S_p_A(p)}   |   B = {S_p_B(p)}")

print()
print("sum() over a generator of sympy exprs, p=1:")
gen = (sp.factorial(j) * S[2][j] * binom_poly(x, j) for j in range(1, 3))
print("  list(gen) =", list(gen))
print("  sum again =", sum(sp.factorial(j) * S[2][j] * binom_poly(x, j)
                          for j in range(1, 3)))
print("  builtin sum start value:", sum([]))
