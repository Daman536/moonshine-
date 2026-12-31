import io, sys, json

def tail(path, n=200):
    with io.open(path, 'r', encoding='utf-8', errors='replace') as f:
        lines = f.read().splitlines()
    print("### FILE", path, "total lines", len(lines))
    for ln in lines[-n:]:
        print(ln)

if __name__ == '__main__':
    p = sys.argv[1] if len(sys.argv) > 1 else 'memory/research_log.md'
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 200
    tail(p, n)
