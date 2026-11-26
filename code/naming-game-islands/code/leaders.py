"""Who leads big islands, against what individuals say first: one table over the E1 grids.

Per grid and object: the first-word mode (round 0, empty memory, all islands of all sizes pooled) and its share; the
n = 32 leader, the word leading the most of the 40 islands at n = 32, where an island's leader is its commonest word
over the last five rounds (ties split the island's one count, as in society/prereg-fresh.md); how many islands it
leads, its own first-word share and rank; and how many islands the first-word mode leads there.

  python society/leaders.py runs/society/<exp> [...] [--n 32] [--json OUT]
"""
import argparse, collections, gzip, json, os


def islands(run, n):
    for line in open(os.path.join(run, "results.jsonl"), encoding="utf-8"):
        if not line.strip():
            continue
        r = json.loads(line)
        with gzip.open(os.path.join(run, "traces", r["iid"] + ".json.gz"), "rt", encoding="utf-8") as f:
            yield r, json.load(f)


def table(run, n):
    first = None
    lead = None
    count = 0
    for r, tr in islands(run, None):
        k = len(tr[0])
        if first is None:
            first = [collections.Counter() for _ in range(k)]
            lead = [collections.Counter() for _ in range(k)]
        for j in range(k):
            first[j].update(w for a, b, wa, wb in tr[0][j] for w in (wa, wb))
        if r["n"] != n:
            continue
        count += 1
        for j in range(k):
            tail = collections.Counter(w for rnd in tr[-5:] for a, b, wa, wb in rnd[j] for w in (wa, wb))
            top = max(tail.values())
            tied = [w for w, c in tail.items() if c == top]
            for w in tied:
                lead[j][w] += 1 / len(tied)
    rows = []
    for j in range(len(first)):
        fw = first[j]
        tot = sum(fw.values())
        ranked = [w for w, _ in sorted(fw.items(), key=lambda t: (-t[1], t[0]))]
        mode = ranked[0]
        best = max(lead[j].values())
        leaders = sorted(w for w, c in lead[j].items() if c == best)
        rows.append({
            "object": j, "mode": mode, "mode_share": fw[mode] / tot,
            "leader": leaders, "leader_islands": best,
            "leader_share": [fw[w] / tot for w in leaders],
            "leader_rank": [ranked.index(w) + 1 if w in fw else None for w in leaders],
            "mode_islands": lead[j][mode], "islands": count, "first_words": tot})
    return rows


def fmt(x):
    return f"{x:g}" if isinstance(x, float) else str(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--n", type=int, default=32)
    ap.add_argument("--json")
    a = ap.parse_args()
    out = {}
    for run in a.runs:
        name = os.path.basename(os.path.normpath(run))
        rows = table(run, a.n)
        out[name] = rows
        print(f"== {name} (n = {a.n}, {rows[0]['islands']} islands; first words from {rows[0]['first_words']} answers)")
        for t in rows:
            lw = "/".join(t["leader"])
            rank = "/".join("never" if k is None else str(k) for k in t["leader_rank"])
            share = "/".join(f"{s:.3f}" for s in t["leader_share"])
            mode = "the mode" if t["mode"] in t["leader"] else f"mode {t['mode']} ({t['mode_share']:.2f}) leads {fmt(t['mode_islands'])}"
            print(f"  obj {t['object']}: {lw} leads {fmt(t['leader_islands'])}; first-word share {share}, rank {rank}; {mode}")
        rare = sum(1 for t in rows if all(s < 0.05 for s in t["leader_share"]))
        modal = sum(1 for t in rows if t["mode"] in t["leader"])
        print(f"  leader is the first-word mode on {modal} of {len(rows)}; under 5% of first words on {rare}")
    if a.json:
        json.dump(out, open(a.json, "w", encoding="utf-8"), indent=1)


if __name__ == "__main__":
    main()
