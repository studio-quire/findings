"""Does a word win once it appears? Per island size n, for one word W of one object:
how many islands W ever appears in, the round it first appears, and how often it wins (top word, settled) given it
appeared vs. not; "lead" counts islands whose commonest word over their last five rounds is W, settled or not
(the measure that doesn't move with a wording's settling speed). If the cond probe is right (W beats the rivals head to head), wins should follow appearance, and
S_pop's rise with n should be mostly "big islands are more likely to coin W before locking in".

  python society/invade.py RESULTS.jsonl OBJ WORD
"""
import collections, sys
from transitions import load


def main(results, obj, word):
    by_n = collections.defaultdict(list)
    for r, tr in load(results, 0):
        first = None; uses = 0; tail = collections.Counter()
        for t, rnd in enumerate(tr):
            ws = [w for a, b, wa, wb in rnd[obj] for w in (wa, wb)]
            k = ws.count(word)
            uses += k
            if k and first is None:
                first = t
            if t >= len(tr) - 5:
                tail.update(ws)
        o = r["objects"][obj]
        won = o["top"] == word and o["share"] >= 0.8
        lead = tail.most_common(1)[0][0] == word
        by_n[r["n"]].append((first, won, uses, lead))
    print(f"object {obj}, word {word!r}")
    print(f"{'n':>3s} {'isl':>4s} {'appears':>8s} {'win|app':>8s} {'lead|app':>8s} {'win|not':>8s} {'first round (median)':>21s}")
    for n in sorted(by_n):
        L = by_n[n]
        app = [x for x in L if x[0] is not None]
        nap = [x for x in L if x[0] is None]
        fr = sorted(x[0] for x in app)
        med = fr[len(fr) // 2] if fr else float("nan")
        wa = sum(x[1] for x in app); wn = sum(x[1] for x in nap); la = sum(x[3] for x in app)
        print(f"{n:3d} {len(L):4d} {len(app):8d} {wa:4d}/{len(app):<3d} {la:4d}/{len(app):<3d} {wn:4d}/{len(nap):<3d} {med:>12}")
        late = [x for x in app if x[0] >= 5]
        if late:
            print(f"      first seen at round >= 5: {len(late)}, won {sum(x[1] for x in late)}")


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
