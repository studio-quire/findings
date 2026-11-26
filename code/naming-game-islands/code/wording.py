"""Compare E1 runs of one model under different wordings, using the traces.

  python society/wording.py runs/society/<expA> runs/society/<expB> ...

The results' "settled" reads one last round, so one defector unsettles an island of 4 (share 0.75) but not one of 32.
Here a convention is read over the last five rounds played instead: the top word's share of everything said there.
Islands that stopped early (everyone agreed for three rounds) count as they ended.

Per run and n: mean last-5 top share, share of islands reaching 0.8 on it, early stops, and the keep rates that drive
the dynamics. Then the n = 32 trajectory, and per object how many islands agree on one word (last-5 share >= 0.8).
"""
import collections, gzip, json, os, re, sys

sys.path.insert(0, os.path.dirname(__file__))
import objects as objs

LAST = 5


def load(run):
    rows = [json.loads(l) for l in open(os.path.join(run, "results.jsonl"), encoding="utf-8") if l.strip()]
    for r in rows:
        with gzip.open(os.path.join(run, "traces", r["iid"] + ".json.gz"), "rt", encoding="utf-8") as f:
            yield r, json.load(f)


def words(rnd_obj):
    return [w for a, b, wa, wb in rnd_obj for w in (wa, wb)]


def desc_stems(d):
    return {w[:4] for w in re.findall(r"[a-z]+", d.lower()) if len(w) >= 4}


def from_description(word, stems):
    return any(s in word.lower() for s in stems)


def summarise(run):
    per_n = collections.defaultdict(lambda: collections.Counter())
    share5 = collections.defaultdict(list)
    traj = collections.defaultdict(list)
    conv = collections.defaultdict(collections.Counter)
    first = collections.Counter()
    stems = None
    for r, tr in load(run):
        n, k = r["n"], len(r["objects"])
        if stems is None:
            stems = [desc_stems(d) for d in objs.objects(r["objects_seed"], k)]
        c = per_n[n]
        c["islands"] += 1
        c["early"] += len(tr) < r["rounds"]
        for j in range(k):
            tail = collections.Counter(w for rnd in tr[-LAST:] for w in words(rnd[j]))
            top, cnt = tail.most_common(1)[0]
            s = cnt / sum(tail.values())
            share5[n].append(s)
            c["cells"] += 1
            if s >= 0.8:
                c["agreed"] += 1
                conv[(n, j)][top] += 1
                c["agreed_lex"] += from_description(top, stems[j])
            for w in words(tr[0][j]):
                first["lex" if from_description(w, stems[j]) else "other"] += 1
            prev = {}
            for t, rnd in enumerate(tr):
                now = {}
                for a, b, wa, wb in rnd[j]:
                    now[a] = (wa, wb)
                    now[b] = (wb, wa)
                for ag, (w, _) in now.items():
                    if ag in prev:
                        pw, pt = prev[ag]
                        key = "m" if pw == pt else "f"
                        c[key] += 1
                        c["keep_" + key] += w == pw
                        if key == "f":
                            c["adopt_f"] += w == pt
                prev = now
                if n == max(per_n):
                    said = collections.Counter(words(rnd[j]))
                    traj[(n, t)].append(said.most_common(1)[0][1] / sum(said.values()))
    return per_n, share5, traj, conv, first


def main(runs):
    res = {run: summarise(run) for run in runs}
    for run, (per_n, share5, traj, conv, first) in res.items():
        lex = first["lex"] / max(1, sum(first.values()))
        print(f"\n=== {os.path.basename(run.rstrip('/'))}: first words from the description {lex:.2f}")
        print(f"{'n':>3} {'last5 share':>11} {'agreed':>7} {'lex':>5} {'early':>6} {'keep|m':>7} {'keep|f':>7} {'adopt|f':>8}")
        for n in sorted(per_n):
            c = per_n[n]
            print(f"{n:3d} {sum(share5[n]) / len(share5[n]):11.2f} {c['agreed'] / c['cells']:7.2f} "
                  f"{c['agreed_lex'] / max(1, c['agreed']):5.2f} {c['early'] / c['islands']:6.2f} "
                  f"{c['keep_m'] / max(1, c['m']):7.3f} {c['keep_f'] / max(1, c['f']):7.3f} "
                  f"{c['adopt_f'] / max(1, c['f']):8.3f}")
        top_n = max(per_n)
        ts = sorted({t for n, t in traj if n == top_n})
        marks = [t for t in ts if t in (0, 2, 5, 10, 15, 20, 25, 29)]
        print(f"n = {top_n} mean top share by round: "
              + "  ".join(f"t{t}: {sum(traj[(top_n, t)]) / len(traj[(top_n, t)]):.2f}" for t in marks))
        k = 1 + max(j for _, j in conv) if conv else 0
        for j in range(k):
            print(f"  object {j}, n = {top_n}: " + ", ".join(f"{w} {x}" for w, x in conv[(top_n, j)].most_common(4)))


if __name__ == "__main__":
    main(sys.argv[1:])
