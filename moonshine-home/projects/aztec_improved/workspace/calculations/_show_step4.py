import os, json

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
calc = os.path.join(ROOT, "workspace", "calculations")

# any non-.py artifacts (outputs)
print("=== non-.py files in calculations ===")
for f in sorted(os.listdir(calc)):
    p = os.path.join(calc, f)
    if os.path.isfile(p) and not f.endswith(".py"):
        print(f"{f:45s} {os.path.getsize(p):8d}")

print("\n=== derive_step4_mechanism.py ===")
print(open(os.path.join(calc, "derive_step4_mechanism.py"), encoding="utf-8").read())
