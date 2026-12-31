import os, json, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
print("ROOT:", ROOT)

calc = os.path.join(ROOT, "workspace", "calculations")
print("\n=== calculations dir ===")
for f in sorted(os.listdir(calc)):
    p = os.path.join(calc, f)
    if os.path.isfile(p):
        print(f"{f:45s} {os.path.getsize(p):8d}")

log = os.path.join(ROOT, "memory", "research_log.md")
print("\n=== research_log.md (size %d) ===" % os.path.getsize(log))
txt = open(log, encoding="utf-8").read()
print(txt[-12000:])
