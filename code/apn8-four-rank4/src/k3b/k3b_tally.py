"""k3b_tally.py -- tally search B slice outputs (Claude Opus 5.5, 2026-11-24).

usage: python apn/k3b_tally.py <expected level-1 node count> <slice output files...>
Checks that every level-1 index 0..n-1 appears exactly once across the files (an index run twice, after an eviction
and resume, must give identical counts), that every file ends with DONE, and prints node totals and every SOL line.
Exit code 0 only if the run is complete and consistent.
"""
import sys, re

def main():
    n = int(sys.argv[1])
    files = sys.argv[2:]
    seen = {}
    sols = []
    done = {}
    headers = set()
    bad = []
    for f in files:
        done[f] = False
        for line in open(f, encoding="utf-8", errors="replace"):
            if line.startswith("DONE"):
                done[f] = True
            elif line.startswith("# level-1 nodes:"):
                headers.add(int(line.split(":")[1]))
            elif line.startswith("R "):
                m = re.match(r"R (\d+) coset (\w+) cover (\d+) orbit (\d+) cand1 (\d+) nodes ((?:\d+ )+)early ((?:\d+ )+)sols (\d+) ms (\d+)", line)
                if not m:
                    bad.append(line.strip()); continue
                i = int(m.group(1))
                rec = (m.group(2), tuple(int(x) for x in m.group(6).split()), int(m.group(8)))
                if i in seen and seen[i] != rec:
                    bad.append(f"index {i} differs between runs: {seen[i]} vs {rec}")
                seen[i] = rec
            elif line.startswith("SOL"):
                sols.append(line.strip())
    missing = [i for i in range(n) if i not in seen]
    extra = [i for i in seen if i < 0 or i >= n]
    tot = None
    for rec in seen.values():
        v = rec[1]
        tot = list(v) if tot is None else [a + b for a, b in zip(tot, v)]
    nsol = sum(rec[2] for rec in seen.values())
    print(f"files {len(files)}, DONE in {sum(done.values())}; level-1 node count in headers {sorted(headers)}")
    print(f"indices seen {len(seen)} of {n}; missing {len(missing)} {missing[:10]}; out of range {len(extra)}")
    print(f"nodes by level {tot}; solutions {nsol}; SOL lines {len(sols)}")
    for s in sols:
        print(s)
    for b in bad[:20]:
        print("BAD:", b)
    ok = not missing and not extra and not bad and all(done.values()) and headers == {n}
    print("COMPLETE" if ok else "INCOMPLETE OR INCONSISTENT")
    sys.exit(0 if ok else 1)

if __name__ == "__main__":
    main()
