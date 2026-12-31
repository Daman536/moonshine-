"""Isolate the failure: check the two primitive identities separately."""
import sympy as sp

x = sp.symbols('x')


def falling(y, m):
    r = sp.Integer(1)
    for i in range(m):
        r *= (y - i)
    return r


def st(p, j):
    return sp.Integer(sp.functions.combinatorial.numbers.stirling(p, j, 2))


print("--- (I) Delta x^fall(m) = m * (x-1)^fall(m-1) ?  [forward difference]")
for m in range(1, 5):
    lhs = sp.expand(falling(x, m) - falling(x - 1, m))
    rhs = sp.expand(m * falling(x - 1, m - 1))
    print(f"  m={m}: {lhs == rhs}   lhs={sp.factor(lhs)}  rhs={sp.factor(rhs)}")

print("--- (II) x^p = sum_j S(p,j) x^fall(j) ?")
for p in range(0, 6):
    lhs = sp.expand(x**p)
    rhs = sp.expand(sum(st(p, j) * falling(x, j) for j in range(p + 1)))
    print(f"  p={p}: {sp.expand(lhs - rhs) == 0}   diff={sp.expand(lhs - rhs)}")

print("--- (III) Delta (x+1)^fall(m) = m * x^fall(m-1) ?")
for m in range(1, 5):
    lhs = sp.expand(falling(x + 1, m) - falling(x, m))
    rhs = sp.expand(m * falling(x, m - 1))
    print(f"  m={m}: {lhs == rhs}   lhs={sp.factor(lhs)}  rhs={sp.factor(rhs)}")

print("--- (IV) Delta (x+1)^fall(m) = m * (x+1)^fall(m-1) ?")
for m in range(1, 5):
    lhs = sp.expand(falling(x + 1, m) - falling(x, m))
    rhs = sp.expand(m * falling(x + 1, m - 1))
    print(f"  m={m}: {lhs == rhs}   lhs={sp.factor(lhs)}  rhs={sp.factor(rhs)}")
