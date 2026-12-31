import sys, io
p = sys.argv[1]
with io.open(p, encoding="utf-8") as f:
    print(f.read())
