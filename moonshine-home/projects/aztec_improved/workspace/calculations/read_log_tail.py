"""Extract problem definition and the most recent research-log entries for state recovery."""
import re, sys, io

LOG = "memory/research_log.md"
PROB = "workspace/problem.md"

with io.open(PROB, encoding="utf-8") as f:
    print("=" * 70)
    print("PROBLEM.MD (full)")
    print("=" * 70)
    print(f.read())

with io.open(LOG, encoding="utf-8") as f:
    text = f.read()

print("=" * 70)
print("RESEARCH LOG: total chars =", len(text))
print("=" * 70)

# Split on record headers of the form '## <timestamp> ... / rec-<id> / ...'
parts = re.split(r"(?m)^(?=## )", text)
print("number of '## ' blocks:", len(parts))

# Print the last 6 blocks, truncated per block
for blk in parts[-6:]:
    print("-" * 70)
    print(blk[:3000])
    if len(blk) > 3000:
        print("...[truncated, block len = %d]" % len(blk))
