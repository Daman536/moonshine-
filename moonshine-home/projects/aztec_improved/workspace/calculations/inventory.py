"""Inventory of workspace/calculations: what actually exists on disk."""
import os, sys

base = os.path.dirname(os.path.abspath(__file__))
files = sorted(os.listdir(base))
print("=== workspace/calculations (%d entries) ===" % len(files))
for f in files:
    p = os.path.join(base, f)
    if os.path.isdir(p):
        print("  [dir] %s" % f)
    else:
        print("  %8d  %s" % (os.path.getsize(p), f))

ws = os.path.dirname(base)
print("\n=== workspace ===")
for f in sorted(os.listdir(ws)):
    p = os.path.join(ws, f)
    if os.path.isdir(p):
        print("  [dir] %s" % f)
    else:
        print("  %8d  %s" % (os.path.getsize(p), f))
