"""Diagnose why S_p(x) collapsed to x**(p+1)."""
import sympy as sp

x = sp.symbols('x')


def stirling2_table(nmax):
    S = [[0] * (nmax + 1) for _ in range(nmax + 1)]
    S[0][0] = 1
    for m in range(1, nmax + 1):
        for j in range(1, m + 1):
            S[m][j] = j * S[m - 1][j] + S[m - 1][j - 1]
    return S


S = stirling2_table(6)
print("Stirling2 rows:")
for m in range(0, 7):
    print(" m=%d:" % m, S[m][:m + 2])

print()
print("sp.factorial(j) for j=1..4:", [sp.factorial(j) for j in range(1, 5)])
print("type:", type(sp.factorial(3)))

print()
print("falling(x,3) =", sp.expand((x) * (x - 1) * (x - 2)))
print("binom_poly(x,3) =", sp.expand((x) * (x - 1) * (x - 2) / sp.factorial(3)))

print()
print("term-by-term for p=1 (expect j=1: 1!*S(2,1)*C(x,1)=x ; j=2: 2!*S(2,2)*C(x,2)=x(x-1))")
p = 1
for j in range(1, p + 2):
    term = sp.factorial(j) * S[p + 1][j] * sp.expand(
        sp.prod([(x - i) for i in range(j)]) / sp.factorial(j))
    print(f"  j={j}: S(p+1,j)={S[p+1][j]}, term={sp.expand(term)}")
