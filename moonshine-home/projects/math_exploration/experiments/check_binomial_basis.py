"""
Sanity check for the candidate main theorem:

  S_p(x) = sum_{j=1}^{p+1} j! * S(p+1, j) * C(x, j)

where S(m,j) = Stirling numbers of the second kind, C(x,j) = x(x-1)...(x-j+1)/j!.

Claims to test numerically:
  (1) S_p(x) - S_p(x-1) == x^p  identically (as polynomials in x)
  (2) S_p(0) == 0
  (3) S_p(n) == sum_{k=1}^n k^p  for small n
  (4) S_p(-1) == 0  ONLY for p >= 1  (p=0 is the known exception: S_0(x)=x)
  (5) leading coefficient of S_p is 1/(p+1)
  (6) p=1 gives x(x+1)/2 ; p=2 gives x(x+1)(2x+1)/6 ; p=3 gives [x(x+1)/2]^2
  (7) S_p(x) = sum_{j=1}^{p+1} j! S(p+1,j) C(x,j) equals the falling-factorial form
      sum_{j} S(p+1,j) * x^{underline j} / (j) * ... (checked via direct expansion)
  (8) uniqueness: Delta D = 0 and D(0)=0 forces D=0 (checked on a generic polynomial)
"""
import sympy as sp

x = sp.symbols('x')


def stirling2_table(nmax):
    """S(m,j) for 0<=m<=nmax, 0<=j<=nmax."""
    S = [[0] * (nmax + 1) for _ in range(nmax + 1)]
    S[0][0] = 1
    for m in range(1, nmax + 1):
        for j in range(1, m + 1):
            S[m][j] = j * S[m - 1][j] + S[m - 1][j - 1]
    return S


PMAX = 8
S = stirling2_table(PMAX + 1)


def falling(xx, j):
    """Falling factorial xx^{underline j} as an explicit polynomial."""
    out = sp.Integer(1)
    for i in range(j):
        out *= (xx - i)
    return sp.expand(out)


def binom_poly(xx, j):
    """C(xx, j) as an explicit polynomial (avoids sp.binomial in sp.Poly)."""
    return sp.expand(falling(xx, j) / sp.factorial(j))


def S_p(p):
    """The conjectured polynomial S_p(x), expanded into explicit polynomial form."""
    return sp.expand(sum(sp.factorial(j) * S[p + 1][j] * binom_poly(x, j)
                         for j in range(1, p + 2)))


print("=== (1),(2),(4),(5): polynomial identities ===")
results = {}
for p in range(0, PMAX + 1):
    Sp = S_p(p)
    diff = sp.expand(Sp - Sp.subs(x, x - 1) - x**p)
    ok1 = (diff == 0)
    ok2 = (sp.expand(Sp.subs(x, 0)) == 0)
    val_m1 = sp.expand(Sp.subs(x, -1))
    ok4 = (val_m1 == 0)
    lead = sp.Poly(Sp, x).all_coeffs()[0]
    ok5 = sp.simplify(lead - sp.Rational(1, p + 1)) == 0
    results[p] = (ok1, ok2, ok4, ok5)
    print(f"p={p}: Delta-identity={ok1}, S_p(0)=0:{ok2}, S_p(-1)={val_m1} (zero:{ok4}), "
          f"lead=1/(p+1):{ok5}   S_p = {sp.factor(Sp)}")

print()
print("=== (4) corrected statement: S_p(-1)=0 for p>=1, and S_0(-1)=-1 ===")
print("S_0(-1) =", sp.expand(S_p(0).subs(x, -1)), "(expected -1)")
print("all p>=1 have S_p(-1)=0:", all(results[p][2] for p in range(1, PMAX + 1)))
print("x(x+1) divides S_p for p>=1:",
      all(sp.simplify(sp.rem(sp.Poly(S_p(p), x), sp.Poly(x * (x + 1), x))) == 0
          for p in range(1, PMAX + 1)))

print()
print("=== (3): S_p(n) == sum_{k=1}^n k^p for n=0..12 ===")
allok = True
for p in range(0, PMAX + 1):
    Sp = S_p(p)
    for n in range(0, 13):
        lhs = sp.expand(Sp.subs(x, n))
        rhs = sum(k**p for k in range(1, n + 1))
        if sp.simplify(lhs - rhs) != 0:
            allok = False
            print(f"MISMATCH p={p} n={n}: {lhs} vs {rhs}")
print("all power-sum values match:", allok)

print()
print("=== (6): classical closed forms ===")
print("p=1:", sp.factor(S_p(1)), "  expected x(x+1)/2")
print("p=2:", sp.factor(S_p(2)), "  expected x(x+1)(2x+1)/6")
print("p=3:", sp.factor(S_p(3)), "  expected x^2(x+1)^2/4")
print("p=3 equals (x(x+1)/2)^2 :",
      sp.simplify(S_p(3) - (x * (x + 1) / 2) ** 2) == 0)
print("p=1 equals x(x+1)/2 :", sp.simplify(S_p(1) - x * (x + 1) / 2) == 0)
print("p=2 equals x(x+1)(2x+1)/6 :",
      sp.simplify(S_p(2) - x * (x + 1) * (2 * x + 1) / 6) == 0)

print()
print("=== (7): consistency with the Stirling power-sum identity ===")
# x^p = sum_j S(p,j) x^{underline j}; summing over x=1..n and using
# sum_{x=1}^n x^{underline j} = n^{underline j+1}/(j+1) gives
# sum_{k=1}^n k^p = sum_j S(p,j) * n^{underline j+1}/(j+1).
# Reindexing j+1 -> i gives sum_i S(p,i-1) * n^{underline i}/i.
# Our claim is sum_i i! S(p+1,i) C(n,i) = sum_i S(p+1,i) n^{underline i}.
# These agree iff S(p,i-1) = i * S(p+1,i) ... check the actual relation:
ok7 = True
for p in range(0, PMAX + 1):
    lhs = sp.expand(sum(S[p][j] * falling(x, j + 1) / (j + 1) for j in range(0, p + 1)))
    rhs = S_p(p)
    same = sp.simplify(lhs - rhs) == 0
    ok7 = ok7 and same
    print(f"p={p}: falling-factorial sum equals S_p(x): {same}")
print("all p agree:", ok7)

print()
print("=== (8): uniqueness -- Delta D = 0 and D(0)=0 forces D=0 ===")
cs = sp.symbols('c0:6')
D = sum(cs[i] * x**i for i in range(6))
eqs = sp.Poly(sp.expand(D - D.subs(x, x - 1)), x).all_coeffs()
sol = sp.solve(eqs, cs, dict=True)
print("solutions of Delta D = 0 for deg<=5:", sol)
for s in sol:
    Dsub = sp.expand(D.subs(s))
    print("  then D =", Dsub, "| D(0) =", sp.expand(Dsub.subs(x, 0)))
