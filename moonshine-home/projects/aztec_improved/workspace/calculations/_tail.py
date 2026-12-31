import sys, io, os

p = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else 6000
with io.open(p, encoding="utf-8") as f:
    s = f.read()
print("LEN", len(s))
print(s[-n:])
