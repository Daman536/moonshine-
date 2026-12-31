import sympy as sp
x = sp.symbols('x')
for p in range(0, 5):
    row = [sp.functions.combinatorial.numbers.stirling(p, j, 2) for j in range(p + 1)]
    print(p, row)
print("sympy version:", sp.__version__)
# manual check p=2: S(2,1)=1, S(2,2)=1 -> x + x(x-1) = x^2  OK
print("manual p=2:", sp.expand(1*x + 1*x*(x-1)))
# what does sympy's stirling(p,j,2) give for p=2?
print("stirling(2,1,2) =", sp.functions.combinatorial.numbers.stirling(2, 1, 2))
print("stirling(2,2,2) =", sp.functions.combinatorial.numbers.stirling(2, 2, 2))
print("stirling(3,1,2) =", sp.functions.combinatorial.numbers.stirling(3, 1, 2))
print("stirling(3,2,2) =", sp.functions.combinatorial.numbers.stirling(3, 2, 2))
print("stirling(3,3,2) =", sp.functions.combinatorial.numbers.stirling(3, 3, 2))
