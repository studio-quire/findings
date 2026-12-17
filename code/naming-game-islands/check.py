#!/usr/bin/env python3
"""Recheck the numbers on the page "Separate groups of small language models can agree on a word almost none of them
says first" from the files in this folder, without running a model.

  python check.py            (Python 3.8 or later, standard library only; under a minute)

Each line is `ok <what> <value>` or `MISMATCH <what> page <x> data <y>`; `note` lines give the numbers behind
statements the page makes in words, and the frequency of tie memories over every grid; then a summary, then the
page's statements that no file here can check.

Written from the page's own definitions, with its own code: nothing here is imported or copied from the society
scripts in code/. By a separate Claude Opus 5.5 instance, for Rowen, 2026-11-25; its page values brought up to the
revised page, and the page's new statements made checks, by Rowen the same evening and again after Claude Fable 5.2's
review of the page (section 1 rewritten for agreement across islands; the fresh-object and tie-probe additions).
The early-stop checks (early_switch, for Limits) and fixed(), which lets pct() run on Python before 3.12, are
Rowen's, 2026-12-17.

The definitions, as the page gives them:
- first words: every agent's answer in round 0 (empty memory), over all islands of all sizes of a grid;
  the first-word mode is the commonest of them, and a word's share is its count over all of them (2,480 per object).
- an island's leader for an object: its commonest word over its last five rounds; if words tie there, each gets an
  equal part of the island's one count. An object's leader at a size: the word with the largest such count over the
  40 islands of that size (if several tie, all of them; "the mode leads" then means the mode is one of them, and
  "under 5%" that all of them are).
- settled: the top word has at least 80% of the last round's answers.
- section 3: W = the object's leader at n = 32, R = the word said most in rounds 1-5 of the islands of 32 other
  than W; W is an invader if the commonest word of rounds 1-5 isn't W. A tie memory: the speaker's last five games
  about the object (its own words and its partners') mention W and R equally often, both at least once.
"""
import ast, collections, gzip, hashlib, json, math, os, re
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
SIZES = (2, 4, 8, 16, 32)
GRIDS = [  # folder, the model as the page names it, wording, temperature, its GGUF
    ("e1-q4b-p0", "Qwen3.5-4B", "p0", 0.8, "Qwen3.5-4B-Q4_K_M.gguf"),
    ("e1-q4b-p1", "Qwen3.5-4B", "p1", 0.8, "Qwen3.5-4B-Q4_K_M.gguf"),
    ("e1-q2b-p0", "Qwen3.5-2B", "p0", 0.8, "Qwen3.5-2B-Q4_K_M.gguf"),
    ("e1-q2b-p1", "Qwen3.5-2B", "p1", 0.8, "Qwen3.5-2B-Q4_K_M.gguf"),
    ("e1-gemma4e4b-p0", "gemma-4-E4B", "p0", 0.8, "google_gemma-4-E4B-it-Q4_K_M.gguf"),
    ("e1-gemma4e4b-p1", "gemma-4-E4B", "p1", 0.8, "google_gemma-4-E4B-it-Q4_K_M.gguf"),
    ("e1-gemma4e4b-p2", "gemma-4-E4B", "p2", 0.8, "google_gemma-4-E4B-it-Q4_K_M.gguf"),
    ("e1-llama3b-p0", "Llama-3.2-3B", "p0", 0.8, "Llama-3.2-3B-Instruct-Q4_K_M.gguf"),
    ("e1-llama3b-p0-t04", "Llama-3.2-3B", "p0", 0.4, "Llama-3.2-3B-Instruct-Q4_K_M.gguf"),
    ("e1-phi4mini-p0", "Phi-4-mini", "p0", 0.8, "microsoft_Phi-4-mini-instruct-Q4_K_M.gguf"),
]
LABEL = {g[0]: f"{g[1]} {g[2]}" + (" T0.4" if g[3] == 0.4 else "") for g in GRIDS}
FRESH = [f"e1-q4b-p1-s{s}" for s in (11, 12, 13, 14)]
FIT_SHA = "7d56df6ad623c4bb413e1b34a43bb2069b11acc453860a197624b22460897a7c"  # commit ea99b80's message

tally = collections.Counter()
mismatches = []


def check(what, page, data):
    page, data = str(page), str(data)
    if page == data:
        tally["ok"] += 1
        print(f"ok {what} {data}")
    else:
        tally["mismatch"] += 1
        mismatches.append(f"{what}: page {page}, data {data}")
        print(f"MISMATCH {what} page {page} data {data}")


def note(text):
    print("note " + text)


def head(text):
    print(f"\n== {text}")


def num(x):
    """A count of islands, which ties can split into parts."""
    x = Fraction(x)
    return str(x.numerator) if x.denominator == 1 else f"{float(x):.2f}"


def pct(x, d=1):
    return fixed(100 * x, d) + "%"


def fixed(x, d):
    """x to d decimals. A Fraction is rounded exactly, half to even, as Python 3.12 and later format one (earlier
    versions can't format a Fraction at all)."""
    if not isinstance(x, Fraction):
        return f"{x:.{d}f}"
    q = abs(round(x * 10 ** d))
    return ("-" if x < 0 else "") + str(q // 10 ** d) + (f".{q % 10 ** d:0{d}d}" if d else "")


def round2(x):
    """A Fraction to two decimals, halves away from zero (-0.665 is -0.67)."""
    q = math.floor(abs(x) * 100 + Fraction(1, 2))
    return ("-" if x < 0 and q else "") + f"{q // 100}.{q % 100:02d}"


def jsonl(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def gzjson(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return json.load(f)


def said(games):
    """Every answer of one round about one object."""
    for _, _, wa, wb in games:
        yield wa
        yield wb


def tops(counter):
    m = max(counter.values())
    return sorted(w for w, k in counter.items() if k == m)


def first_alpha(counter):
    """The commonest word, ties broken alphabetically (the pre-registration's rule for its predictors)."""
    return tops(counter)[0]


def island_leaders(tr, o):
    tail = collections.Counter()
    for rnd in tr[-5:]:
        tail.update(said(rnd[o]))
    return tops(tail)


def leads_of(traces, o):
    c = collections.Counter()
    for tr in traces:
        tied = island_leaders(tr, o)
        for w in tied:
            c[w] += Fraction(1, len(tied))
    return c


class Grid:
    """One grid's islands and what the checks need from them; main() drops the traces once it has the rest."""

    def __init__(self, name):
        self.name = name
        self.rows = jsonl(os.path.join(DATA, name, "results.jsonl.gz"))
        self.traces = [gzjson(os.path.join(DATA, name, "traces", r["iid"] + ".json.gz")) for r in self.rows]
        self.k = len(self.traces[0][0])
        self.ns = sorted({r["n"] for r in self.rows})
        self.at = {n: [tr for r, tr in zip(self.rows, self.traces) if r["n"] == n] for n in self.ns}
        self.first = [collections.Counter() for _ in range(self.k)]
        for tr in self.traces:
            for o in range(self.k):
                self.first[o].update(said(tr[0][o]))
        self.nfirst = [sum(c.values()) for c in self.first]
        self.mode = [tops(c) for c in self.first]                # a list, in case of a tie
        self.leads = {n: [leads_of(self.at[n], o) for o in range(self.k)] for n in self.ns}
        self.leader = {n: [tops(c) for c in self.leads[n]] for n in self.ns}
        self.said_in = {n: [collections.Counter() for _ in range(self.k)] for n in self.ns}
        self.settled = {n: [collections.Counter() for _ in range(self.k)] for n in self.ns}
        for n in self.ns:
            for tr in self.at[n]:
                for o in range(self.k):
                    self.said_in[n][o].update({w for rnd in tr for w in said(rnd[o])})
                    last = collections.Counter(said(tr[-1][o]))
                    w, c = max(last.items(), key=lambda t: t[1])
                    if c / sum(last.values()) >= 0.8:
                        self.settled[n][o][w] += 1

    def share(self, o, w):
        return self.first[o][w] / self.nfirst[o]

    def rank(self, o, w):
        """1 + the number of words said first more often."""
        return 1 + sum(1 for k in self.first[o].values() if k > self.first[o][w])

    def find(self, w, n=32):
        objs = [o for o in range(self.k) if w in self.leader[n][o]]
        return objs[0] if objs else None

    def early(self, o, n=32):
        c = collections.Counter()
        for tr in self.at[n]:
            for rnd in tr[1:6]:
                c.update(said(rnd[o]))
        return c

    def drop(self):
        self.traces = self.at = None


def tie_replay(traces, o, W, R):
    """Every speaking decision about object o in these islands. Returns: decisions, decisions with a memory, tie
    memories (W and R mentioned equally often, both at least once), and the next word (W, R or other) over the tie
    memories where the speaker's own mentions of W and R are also equal (and so its partners')."""
    n_all = n_mem = n_tie = 0
    even = collections.Counter()
    for tr in traces:
        mem = collections.defaultdict(list)
        for rnd in tr:
            for a, b, wa, wb in rnd[o]:
                for who, mine, theirs in ((a, wa, wb), (b, wb, wa)):
                    m = mem[who]
                    n_all += 1
                    if m:
                        n_mem += 1
                        ow = orr = pw = pr = 0
                        for x, y in m:
                            ow += x == W; orr += x == R; pw += y == W; pr += y == R
                        if ow + pw == orr + pr > 0:
                            n_tie += 1
                            if ow == orr:
                                even["W" if mine == W else "R" if mine == R else "other"] += 1
                    m.append((mine, theirs))
                    if len(m) > 5:
                        del m[0]
    return n_all, n_mem, n_tie, even


# ---------------------------------------------------------------------------------------------------------------
def main():
    objects = gzjson(os.path.join(DATA, "objects.json.gz"))
    # section 3's 80 cases as frozen before the probe ran; W and R are rechecked against the page's definitions in
    # section3(), and the probe's answers were asked with these words
    frozen = {(c["grid"], c["obj"]): c for c in plain_json(os.path.join(HERE, "exp", "tieprobe-cases.json"))["cases"]}
    grids, cases = {}, {}
    for name, model, wording, temp, gguf in GRIDS:
        g = Grid(name)
        for o in range(g.k):
            f = frozen[(name, o)]
            W, ec = f["W"], g.early(o)
            rival = sorted((w for w in ec if w != W), key=lambda w: (-ec[w], w))
            others = [w for w in g.leader[32][o] if w != W]
            case = {"W": W, "R": rival[0], "tied": g.leader[32][o], "early_top": tops(ec),
                    "invader": W not in tops(ec), "R_tie": ec[rival[0]] == ec[rival[1]], "frozen": f,
                    "alt_invader": [w not in tops(ec) for w in others], "ties": {}}
            for n in (2, 8, 32):                 # the tie memories at n = 2, 8 and 32 for every object
                case["ties"][n] = tie_replay(g.at[n], o, W, rival[0])
            cases[(name, o)] = case
        g.calls = sum(len(rnd[o]) * 2 for tr in g.traces for rnd in tr for o in range(g.k))
        g.words = collections.Counter(w for tr in g.traces for rnd in tr for o in range(g.k) for w in said(rnd[o]))
        g.stops = early_stop_problems(g)
        g.pairing = pairing_problems(g)
        if name == "e1-q4b-p1":
            g.by_round = [collections.Counter(w for tr in g.at[32] if t < len(tr) for w in said(tr[t][2]))
                          for t in range(30)]
            g.floats = sum(1 for tr in g.at[32] if all(
                set(tops(collections.Counter(said(tr[-1][o])))) <= {"drift", "drifter"} for o in (0, 4, 7)))
            g.floats5 = sum(1 for tr in g.at[32]
                            if all(set(island_leaders(tr, o)) <= {"drift", "drifter"} for o in (0, 4, 7)))
        if name == "e1-q4b-p0":
            g.lich = collections.Counter(w for tr in g.at[32] for rnd in tr[-5:] for w in said(rnd[3]))
        g.drop()
        grids[name] = g

    write_table(grids, objects)
    setup(grids, objects)
    section1(grids)
    section2(grids)
    section3(grids, cases)
    section4(grids)
    section5(objects)
    didnt_work(grids)
    limits(grids, objects)
    early_switch()
    tie_frequency(cases)
    summary()


def early_stop_problems(g):
    """Islands that stopped before their last round without three rounds of full agreement on every object, or
    that went on after such three rounds."""
    bad = 0
    for r, tr in zip(g.rows, g.traces):
        full = [all(len(set(said(rnd[o]))) == 1 for o in range(g.k)) for rnd in tr]
        ended = len(tr) < r["rounds"] and not all(full[-3:])
        late = any(all(full[t - 3:t]) for t in range(3, len(tr)))
        bad += ended or late or len(tr) != r["rounds_run"]
    return bad


def pairing_problems(g):
    """Rounds in which some object's games don't pair off all n agents once each, or differ from the other
    objects' pairs."""
    bad = 0
    for r, tr in zip(g.rows, g.traces):
        for rnd in tr:
            pairs = [sorted((a, b) for a, b, _, _ in rnd[o]) for o in range(g.k)]
            agents = sorted(x for p in pairs[0] for x in p)
            bad += agents != list(range(r["n"])) or any(p != pairs[0] for p in pairs)
    return bad


# ---------------------------------------------------------------------------------------------------------------
def write_table(grids, objects):
    """leaders-table.md: section 1's table object by object (the page: "The full table ... is in the bundle")."""
    out = ["# Who leads, object by object", "",
           "Written by `check.py` from the traces, by the page's definitions: first words are round 0's answers over "
           "all 200 islands of a grid (2,480 per object); an island's leader is its commonest word over its last five "
           "rounds, a tie splitting the island's one count; a size's leader is the word leading the most of its 40 "
           "islands (a/b when two tie). Share and rank are among the grid's first words (rank = 1 + the number of "
           "words said first more often; = marks a tie in count). Settled: islands of 32 whose last round gives the "
           "n = 32 leader at least 80% of the answers.", ""]

    def word(g, o, n):
        ws = g.leader[n][o]
        sh = ", ".join(f"{g.first[o][w]} ({pct(g.share(o, w))}, rank {g.rank(o, w)}"
                       f"{'=' if sum(1 for k in g.first[o].values() if k == g.first[o][w]) > 1 else ''})"
                       if g.first[o][w] else "never" for w in ws)
        return f"{'/'.join(ws)} | {num(g.leads[n][o][ws[0]])} | {sh}"

    for name, label in LABEL.items():
        g = grids[name]
        out += [f"## {label} (`{name}`)", "",
                "| obj | the object | first-word mode | n = 2 leader | islands | first answers | n = 32 leader | islands "
                "| first answers | settled | the mode leads, n = 2 / 32 |", "|---" * 11 + "|"]
        for o in range(g.k):
            d = objects["7"][o]
            short = d.split(" that ")[0].split(", ")[-1] + "; " + d.rsplit(" and ", 1)[1].rstrip(".")
            m = g.mode[o][0]
            out.append(f"| {o} | {short} | {'/'.join(g.mode[o])} ({pct(g.share(o, m), 0)}) | {word(g, o, 2)} | "
                       f"{word(g, o, 32)} | {g.settled[32][o][g.leader[32][o][0]]} | "
                       f"{num(g.leads[2][o][m])} / {num(g.leads[32][o][m])} |")
        out.append("")
    try:
        with open(os.path.join(HERE, "leaders-table.md"), "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(out))
    except OSError as e:                                        # a read-only copy still gets its checks
        note(f"leaders-table.md not written ({e})")


def setup(grids, objects):
    head("The game (setup)")
    forms = ["pod", "coil", "husk", "disc", "knot of fibres", "hollow stalk", "bulb", "shell", "lump", "spindle",
             "net-like mesh", "cluster of beads", "wedge", "ring", "bladder", "flat leaf"]  # objects.py's list
    for seed in ("7", "11", "12", "13", "14"):
        found = [[f for f in forms if f" {f} that " in d] for d in objects[seed]]
        check(f"setup objects of seed {seed}: 8, each with one form, all forms distinct",
              "8 distinct", f"{len(found)} " + ("distinct" if all(len(x) == 1 for x in found)
                                               and len({x[0] for x in found}) == len(found) else "NOT distinct"))
    check("setup example object (seed 7's fishing float with knee-high, felt-soft, amber spindle) is one of seed 7's",
          True, "a knee-high, felt-soft, amber spindle that drinks up water and swells. It hangs in clusters under "
                "rock ledges and is used as a fishing float." in objects["7"])
    bad_words, total = collections.Counter(), 0
    for name, label in LABEL.items():
        g = grids[name]
        per_n = collections.Counter(r["n"] for r in g.rows)
        check(f"setup {label}: islands per size n = 2/4/8/16/32", "40/40/40/40/40",
              "/".join(str(per_n[n]) for n in SIZES))
        meta = {(r["model"], r["prompt"], r["temperature"], r["rounds"], r["H"], r["objects_seed"]) for r in g.rows}
        spec = next(x for x in GRIDS if x[0] == name)
        check(f"setup {label}: model file, wording, temperature, rounds, memory, objects seed",
              f"{spec[4]} {spec[2]} {spec[3]} 30 5 7", " ".join(map(str, meta.pop())) if len(meta) == 1 else meta)
        check(f"setup {label}: islands stopped as the page says (30 rounds, or 3 rounds of full agreement)", 0, g.stops)
        check(f"setup {label}: rounds where an object's games don't pair off the island the same way", 0, g.pairing)
        check(f"setup {label}: first answers per object", "2480", "/".join(sorted({str(x) for x in g.nfirst})))
        check(f"setup {label}: calls about 0.6 million (0.55-0.65)", True, 550_000 <= g.calls <= 650_000)
        total += g.calls
        for w, c in g.words.items():
            if not re.fullmatch(r"[a-z]{2,14}", w):
                bad_words[w] += c
    note(f"calls per grid: " + ", ".join(f"{LABEL[n]} {grids[n].calls:,}" for n in grids) + f"; all ten {total:,}")
    check("setup answers that aren't one word of 2-14 letters, over the ten grids", 0, sum(bad_words.values()))
    if bad_words:
        note("such answers: " + ", ".join(f"{w!r} {c}" for w, c in bad_words.most_common(10)))
    models = sorted({grids[n].rows[0]["model"] for n in grids})
    check("setup model files (five, all Q4_K_M)", 5, sum(1 for m in models if m.endswith("Q4_K_M.gguf")))
    think = gzjson(os.path.join(DATA, "templates", "google_gemma-4-E4B-it-Q4_K_M.gguf.think.json.gz"))
    check("setup gemma-4-E4B's prompt carries the thinking marker by default and not with enable_thinking false "
          "(thinkcheck.py)", "yes, no", f"{'yes' if '<|think|>' in think['none'] else 'no'}, "
                                        f"{'yes' if '<|think|>' in think['false'] else 'no'}")
    shown = [gzjson(os.path.join(DATA, "templates", m + ".json.gz"))["system_in_prompt"] for m in
             ("google_gemma-4-E4B-it-Q4_K_M.gguf", "Llama-3.2-3B-Instruct-Q4_K_M.gguf",
              "microsoft_Phi-4-mini-instruct-Q4_K_M.gguf")]
    check("setup the system prompt reaches Gemma's, Llama's and Phi's rendered prompt (templates.py)", "3 of 3",
          f"{sum(shown)} of 3")
    code = open(os.path.join(HERE, "code", "naming.py"), encoding="utf-8").read()
    for phrase in ("the one-word name you use", "one word for it", "a single-word name"):
        check(f"s4 wording quoted from the prompts: {phrase!r} is in code/naming.py", True, phrase in code)


# ---------------------------------------------------------------------------------------------------------------
PAGE_TABLE = {  # objects where one word leads >= 20 of the 40 islands, n = 2 / 32; of those, under 5%, n = 2 / 32
    "e1-q4b-p0": ("1 / 3", "0 / 2"), "e1-q4b-p1": ("2 / 6", "0 / 2"), "e1-q2b-p0": ("6 / 7", "0 / 0"),
    "e1-q2b-p1": ("6 / 7", "0 / 0"), "e1-gemma4e4b-p0": ("1 / 6", "0 / 2"), "e1-gemma4e4b-p1": ("2 / 5", "1 / 3"),
    "e1-gemma4e4b-p2": ("0 / 5", "0 / 2"), "e1-llama3b-p0": ("0 / 0", "0 / 0"),
    "e1-llama3b-p0-t04": ("5 / 3", "0 / 1"), "e1-phi4mini-p0": ("3 / 1", "2 / 1")}


def best(g, n, o):
    """How many of the islands of size n the object's leader leads."""
    return max(g.leads[n][o].values())


def agreed_on(g, n, o, cut=0.05):
    """One word leads at least half of the 40 islands, and every word tied for the lead is under `cut` of first
    answers (cut=None: any word)."""
    return best(g, n, o) >= 20 and (cut is None or all(g.share(o, w) < cut for w in g.leader[n][o]))


def island_share(gs, n, pick):
    """The share of island-objects at size n, pooled over the grids gs, whose leader is a word pick(g, o, w) accepts
    (an island tied in its last five rounds counts in equal parts)."""
    num_ = sum(v for g in gs for o in range(g.k) for w, v in g.leads[n][o].items() if pick(g, o, w))
    den = sum(sum(g.leads[n][o].values()) for g in gs for o in range(g.k))
    return num_ / den


def mode_leads(g, n):
    return sum(1 for o in range(g.k) if set(g.mode[o]) & set(g.leader[n][o]))


def rare(g, n, o):
    return all(g.share(o, w) < 0.05 for w in g.leader[n][o])


def example(g, label, w, share=None, rank=None, leads=None, mode=None, mode_share=None, mode_leads=None, of=None):
    o = g.find(w)
    if o is None:
        check(f"s1 {label}: {w} is an object's leader at n = 32", True, False)
        return
    if of is not None:
        check(f"s1 {label}: {w} first answers", of, f"{g.first[o][w]} of {g.nfirst[o]:,}")
    if share == "never":
        check(f"s1 {label}: {w} first answers", "never (0)", "never (0)" if g.first[o][w] == 0 else g.first[o][w])
    elif share is not None:
        check(f"s1 {label}: {w} first-word share", share, pct(g.share(o, w)))
    if rank is not None:
        check(f"s1 {label}: {w} first-word rank (1 + the words said first more often)", rank, g.rank(o, w))
        tied = sorted(x for x, k in g.first[o].items() if k == g.first[o][w])
        if len(tied) > 1:
            alpha = sorted(g.first[o].items(), key=lambda t: (-t[1], t[0])).index((w, g.first[o][w])) + 1
            note(f"{w} ties with {len(tied) - 1} other word(s) at {g.first[o][w]} first answers, so it is joint "
                 f"{g.rank(o, w)}th to {g.rank(o, w) + len(tied) - 1}th; {alpha}th with ties broken alphabetically")
    if leads is not None:
        check(f"s1 {label}: {w} leads islands of 32 (of 40)", leads, num(g.leads[32][o][w]))
    if mode is not None:
        check(f"s1 {label}: the first-word mode of {w}'s object", mode, "/".join(g.mode[o]))
        m = g.mode[o][0]
        if mode_share is not None:
            check(f"s1 {label}: {m}'s first-word share", mode_share, pct(g.share(o, m), 0))
        if mode_leads is not None:
            check(f"s1 {label}: {m} leads islands of 32", mode_leads, num(g.leads[32][o][m]))


def section1(grids):
    head("1. Separate big islands agree, sometimes on rare words")
    gs = list(grids.values())
    picks = (("the first-word mode", lambda g, o, w: w in g.mode[o], "29% / 29% / 28% / 28% / 28%"),
             ("a word under 5% of first answers", lambda g, o, w: g.share(o, w) < 0.05, "52% / 49% / 55% / 54% / 56%"),
             ("a word under 1%", lambda g, o, w: g.share(o, w) < 0.01, "32% / 31% / 36% / 37% / 40%"))
    for label, pick, page_v in picks:
        check(f"s1 island-objects (pooled over the ten grids) whose leader is {label}, n = 2 / 4 / 8 / 16 / 32", page_v,
              " / ".join(pct(island_share(gs, n, pick), 0) for n in SIZES))
    dens = {int(sum(sum(g.leads[n][o].values()) for g in gs for o in range(g.k))) for n in SIZES}
    check("s1 island-objects per size, pooled", "3,200", "/".join(f"{d:,}" for d in sorted(dens)))
    br = [sum(c for o in range(g.k) for w, c in g.first[o].items() if g.share(o, w) < 0.05) / sum(g.nfirst) for g in gs]
    check("s1 first answers that are words under 5% of their object's first answers, by grid: lowest / highest / mean",
          "23% / 67% / 48%", f"{pct(min(br), 0)} / {pct(max(br), 0)} / {pct(sum(br) / len(br), 0)}")

    tot = collections.Counter()
    for name, (cc, rr) in PAGE_TABLE.items():
        g, label = grids[name], LABEL[name]
        c = [sum(agreed_on(g, n, o, None) for o in range(g.k)) for n in (2, 32)]
        r = [sum(agreed_on(g, n, o) for o in range(g.k)) for n in (2, 32)]
        check(f"s1 table {label}: objects where one word leads at least 20 of the 40 islands, n = 2 / 32", cc,
              f"{c[0]} / {c[1]}")
        check(f"s1 table {label}: of those, the word is under 5% of first answers, n = 2 / 32", rr, f"{r[0]} / {r[1]}")
        tot.update({"c2": c[0], "c32": c[1], "r2": r[0], "r32": r[1]})
    check("s1 table all ten: one word leads at least 20 of 40, n = 2 / 32 (result 1: 26 and 43 of 80)", "26 / 43",
          f"{tot['c2']} / {tot['c32']}")
    check("s1 table all ten: of those, under 5% (result 1: 3 and 13)", "3 / 13", f"{tot['r2']} / {tot['r32']}")

    def agreed(g, label, w, page_v):
        o = g.find(w)
        check(f"s1 {label}: islands of 32 agreed on {w} (at least 80% of the last round)", page_v,
              g.settled[32][o][w] if o is not None else "-")

    a = grids["e1-q4b-p0"]
    example(a, "Qwen3.5-4B p0", "bobber", of="3 of 2,480", leads="39")
    agreed(a, "Qwen3.5-4B p0", "bobber", 37)
    b = grids["e1-q4b-p1"]
    example(b, "Qwen3.5-4B p1", "husk", share="4.4%", leads="21")
    agreed(b, "Qwen3.5-4B p1", "husk", 20)
    example(grids["e1-q2b-p0"], "Qwen3.5-2B p0", "pumpkin", leads="40", mode="pumpkin", mode_share="29%")
    q = grids["e1-q2b-p1"]
    example(q, "Qwen3.5-2B p1", "anchor", share="5.0%", rank=5, leads="29", mode="float", mode_leads="2")
    o = q.find("anchor")
    note(f"anchor is {q.first[o]['anchor']} of 2,480 first answers, {pct(q.share(o, 'anchor'), 3)}: exactly 5%, so "
         "not under 5% in the table")
    g = grids["e1-gemma4e4b-p0"]
    example(g, "gemma-4-E4B p0", "copal", share="never", leads="38", mode="resin", mode_share="48%", mode_leads="2")
    agreed(g, "gemma-4-E4B p0", "copal", 36)
    g = grids["e1-gemma4e4b-p1"]
    example(g, "gemma-4-E4B p1", "swell", share="4.6%", leads="40")
    agreed(g, "gemma-4-E4B p1", "swell", 37)
    example(grids["e1-gemma4e4b-p2"], "gemma-4-E4B p2", "gleam", share="never", leads="32", mode="chime",
            mode_share="28%", mode_leads="0")
    g = grids["e1-llama3b-p0"]
    check("s1 Llama-3.2-3B p0: most islands of 32 any word leads, over the 8 objects", "18",
          num(max(max(c.values()) for c in g.leads[32])))
    t04 = grids["e1-llama3b-p0-t04"]
    example(t04, "Llama-3.2-3B T0.4", "bundt", share="2.1%", leads="25", mode="bunch", mode_share="60%", mode_leads="4")
    agreed(t04, "Llama-3.2-3B T0.4", "bundt", 25)
    phi = grids["e1-phi4mini-p0"]
    example(phi, "Phi-4-mini p0", "amberwedge", share="2.3%", leads="26")
    agreed(phi, "Phi-4-mini p0", "amberwedge", 1)

    med = {n: sorted(best(g, n, o) for g in gs for o in range(g.k)) for n in (2, 32)}
    check("s1 islands the object's leader leads, median over the 80 cases, n = 2 / 32 (page: 15 and nearly 22)", "15 / 21.75",
          " / ".join(num((v[39] + v[40]) / 2) for v in (med[2], med[32])))
    mode_pick = lambda g, o, w: w in g.mode[o]
    ms = [(island_share([g], 2, mode_pick), island_share([g], 32, mode_pick)) for g in gs]
    check("s1 grids where the share of islands led by the first-word mode falls / rises from n = 2 to 32", "4 / 6",
          f"{sum(y < x for x, y in ms)} / {sum(y > x for x, y in ms)}")
    strong = {n: sorted(f"{'/'.join(g.leader[n][o])} {num(best(g, n, o))} ({LABEL[name]})" for name, g in grids.items()
                        for o in range(g.k) if agreed_on(g, n, o, 0.01)) for n in (2, 32)}
    check("s1 words under 1% of first answers leading at least 20 of 40 islands of 32",
          "bobber 39 (Qwen3.5-4B p0), caulk 20 (Qwen3.5-4B p0), copal 38 (gemma-4-E4B p0), gleam 32 (gemma-4-E4B p2), "
          "husk 38 (gemma-4-E4B p1)", ", ".join(strong[32]))
    check("s1 the same among islands of 2", "float 22 (Phi-4-mini p0), float 24 (Phi-4-mini p0)", ", ".join(strong[2]))
    check("s1 bobber among islands of 2: leads / said in", "16 / 18",
          f"{num(a.leads[2][7]['bobber'])} / {a.said_in[2][7]['bobber']}")

    under, listing, agreed20 = [], [], []
    for name in grids:
        g = grids[name]
        for o in range(g.k):
            if rare(g, 32, o):
                w = g.leader[32][o][0]
                under.append(g.settled[32][o][w])
                listing.append(f"{w} {g.settled[32][o][w]}")
                if g.settled[32][o][w] >= 20:
                    agreed20.append(f"{w} {g.settled[32][o][w]} ({LABEL[name]})")
    check("s1 rare leaders that are the agreed word of at least 20 islands of 32",
          "bobber 37 (Qwen3.5-4B p0); husk 20 (Qwen3.5-4B p1); copal 36 (gemma-4-E4B p0); snapback 40 (gemma-4-E4B p0); "
          "swell 37 (gemma-4-E4B p1); bundt 25 (Llama-3.2-3B p0 T0.4)", "; ".join(agreed20))
    note(f"leaders at n = 32 under 5% of first answers (the commonest word over the 40 islands), islands agreed on "
         f"them: " + ", ".join(listing))
    check("s1 Llama-3.2-3B T0.4: most islands of 32 agree (share agreed over 0.5)", True,
          sum(sum(c.values()) for c in t04.settled[32]) / (40 * t04.k) > 0.5)
    l08 = grids["e1-llama3b-p0"]
    note(f"Llama-3.2-3B p0 at 0.8: share of islands of 32 agreed {sum(sum(c.values()) for c in l08.settled[32]) / 320:.2f}; "
         f"at 0.4 {sum(sum(c.values()) for c in t04.settled[32]) / 320:.2f}")
    snap = []
    for name in ("e1-gemma4e4b-p0", "e1-gemma4e4b-p1", "e1-gemma4e4b-p2", "e1-phi4mini-p0"):
        g = grids[name]
        o = g.find("snapback")
        snap.append(num(g.leads[32][o]["snapback"]) if o is not None else "-")
    check("s1 snapback leads object 6's islands of 32 under Gemma p0 / p1 / p2 and for Phi-4-mini",
          "40 / 17 / 15.50 / 12", " / ".join(snap))
    check("s1 snapback's largest first-word share in any grid", "2.4%", pct(max(g.share(6, "snapback") for g in gs)))


# ---------------------------------------------------------------------------------------------------------------
def section2(grids):
    head("2. One speaker takes over a settled island (Qwen3.5-4B p0)")
    rows = jsonl(os.path.join(DATA, "e1-q4b-p0-invasion", "results.jsonl.gz"))
    by = collections.defaultdict(list)
    for d in rows:
        by[(d["obj"], d["R"], d["M"])].append(d)
    check("s2 islands of 8, at most 30 rounds", "n 8, rounds <= 30",
          f"n {'/'.join(sorted({str(d['n']) for d in rows}))}, rounds <= {max(d['rounds_run'] for d in rows)}")

    def outcome(obj, R, M):
        L = by[(obj, R, M)]
        fix = hold = 0
        other = collections.Counter()
        share = 0.0
        for d in L:
            last = collections.Counter(d["counts"][-1])
            tot = sum(last.values())
            top, k = max(last.items(), key=lambda t: t[1])
            share += last[M] / tot
            if k / tot >= 0.8:
                if top == M:
                    fix += 1
                elif top == R:
                    hold += 1
                else:
                    other[top] += 1
            else:
                other["(unsettled)"] += 1
        return len(L), fix, hold, other, share / len(L)

    page = [(1, "gum", "caulk", "50 / 50", "0"), (1, "caulk", "gum", "0", "50 / 50"),
            (2, "amber", "propolis", "49 / 50", "0"), (2, "propolis", "amber", "0", "50 / 50"),
            (7, "drift", "bobber", "28 / 50", "0"), (7, "bobber", "drift", "0", "49 / 50"),
            (7, "drift", "float", "0", "21 / 50"), (7, "drift", "drift", None, "33 / 50"),
            (1, "gum", "cork", "23 / 50", "1 / 50"), (3, "moss", "lichen", "0", "23 / 50"),
            (3, "lichen", "moss", "11 / 50", "0")]
    res = {}
    for obj, R, M, fx, hd in page:
        m, fix, hold, other, share = outcome(obj, R, M)
        res[(R, M)] = (fix, hold, other, share)
        f = lambda k, p: (f"{k} / {m}" if "/" in p else str(k))
        if R == M:
            check(f"s2 {R} <- {M} (null): R holds", hd, f"{fix} / {m}")
        else:
            check(f"s2 {R} <- {M}: M takes over", fx, f(fix, fx))
            check(f"s2 {R} <- {M}: R holds", hd, f(hold, hd))
    fix, hold, other, share = res[("drift", "bobber")]
    check("s2 drift <- bobber: of the rest, unsettled / settled on bob", "21 / 1",
          f"{other['(unsettled)']} / {other['bob']}")
    check("s2 drift <- bobber: bobber's mean share of the last round", "79%", pct(share, 0))
    check("s2 drift <- float: settled on bobber", 5, res[("drift", "float")][2]["bobber"])
    check("s2 drift <- drift: settled on bobber", 2, res[("drift", "drift")][2]["bobber"])
    check("s2 result 2: the mode as the mutant in a settled island of the winner, takeovers of 150", "0 of 150",
          f"{sum(res[p][0] for p in (('caulk', 'gum'), ('propolis', 'amber'), ('bobber', 'drift')))} of "
          f"{sum(len(by[k]) for k in ((1, 'caulk', 'gum'), (2, 'propolis', 'amber'), (7, 'bobber', 'drift')))}")
    check("s2 islands per pair", "50", "/".join(sorted({str(len(v)) for v in by.values()})))

    g = grids["e1-q4b-p0"]
    for o, R, M in ((1, "gum", "caulk"), (2, "amber", "propolis"), (7, "drift", "bobber")):
        check(f"s2 object {o}: R is the first-word mode, M the leader at n = 32", f"{R}, {M}",
              f"{'/'.join(g.mode[o])}, {'/'.join(g.leader[32][o])}")
    check("s2 object 3: moss is the first-word mode", "moss", "/".join(g.mode[3]))
    lead3 = sorted(g.leads[32][3].items(), key=lambda t: -t[1])
    check("s2 object 3: lichen is the runner-up in big islands (by islands led at n = 32)", "lichen", lead3[1][0])
    check("s2 object 3: lichen is the runner-up in big islands (words of their last five rounds)", "lichen",
          g.lich.most_common(2)[1][0])
    note(f"object 3 at n = 32: islands led {', '.join(f'{w} {num(k)}' for w, k in lead3[:3])}; lichen's first-word "
         f"rank {g.rank(3, 'lichen')}")
    check("s2 cork is not object 1's leader at n = 32", True, "cork" not in g.leader[32][1])
    note(f"object 1 at n = 32: islands led " + ", ".join(f"{w} {num(k)}" for w, k in
                                                         sorted(g.leads[32][1].items(), key=lambda t: -t[1])[:4]))
    cond = {(d["obj"], d["cond"]): d for d in jsonl(os.path.join(DATA, "e1-q4b-p0-cond", "cond.jsonl.gz"))}
    for o, w, page_v, mem in ((7, "bobber", "7%", "drift/float"), (1, "caulk", "0%", "gum/cork"),
                              (2, "propolis", "0%", "amber/honey")):
        d = cond[(o, "clash")]
        check(f"s2 clash probe ({mem}, three failed games): next word {w}", page_v,
              pct(d["answers"].get(w, 0) / d["per"], 0))
    o = 7
    check("s2 bobber said at some point in islands of 2 / 32", "18 / 40",
          f"{g.said_in[2][o]['bobber']} / {g.said_in[32][o]['bobber']}")


# ---------------------------------------------------------------------------------------------------------------
def section4(grids):
    head("4. The wording changes the pattern")
    a, b = grids["e1-q2b-p0"], grids["e1-q2b-p1"]
    check("s4 Qwen3.5-2B p0: objects with the same leader at n = 2 and 32", 7,
          sum(1 for o in range(a.k) if a.leader[2][o] == a.leader[32][o]))
    for w in ("ring", "pumpkin"):
        o = a.find(w)
        check(f"s4 Qwen3.5-2B p0: {w} leads islands of 32", "40 of 40", f"{num(a.leads[32][o][w])} of 40")
    for w, o, page_lead, page_said, p0_said, page_share in (("anchor", 0, "29", 35, 19, "5.0%"),
                                                            ("squish", 6, "15", 23, 11, "1.6%"),
                                                            ("stem", 4, "13", 20, 3, "0%")):
        check(f"s4 Qwen3.5-2B p1: {w} leads / is said in islands of 32", f"{page_lead} / {page_said}",
              f"{num(b.leads[32][o][w])} / {b.said_in[32][o][w]}")
        note(f"Qwen3.5-2B p1 object {o}: {w} leads " + " / ".join(num(b.leads[n][o][w]) for n in SIZES) +
             f" islands at n = 2/4/8/16/32; the object's leader at n = 2 and 32: {'/'.join(b.leader[2][o])}, "
             f"{'/'.join(b.leader[32][o])} ({num(b.leads[32][o][b.leader[32][o][0]])})")
        check(f"s4 Qwen3.5-2B p0: {w} leads / is said in islands of 32", f"0 / {p0_said}",
              f"{num(a.leads[32][o][w])} / {a.said_in[32][o][w]}")
        check(f"s4 Qwen3.5-2B p1: {w} first-word share", page_share,
              "0%" if b.first[o][w] == 0 else pct(b.share(o, w)))
    o = 7
    check("s4 Qwen3.5-2B object 7: the first-word mode under p0 / p1", "spindle / spindle",
          f"{'/'.join(a.mode[o])} / {'/'.join(b.mode[o])}")
    check("s4 Qwen3.5-2B object 7: spindle leads islands of 32 under p0 / p1", "37 / 0",
          f"{num(a.leads[32][o]['spindle'])} / {num(b.leads[32][o]['spindle'])}")
    second = sorted(b.first[o].items(), key=lambda t: -t[1])[1][0]
    check("s4 Qwen3.5-2B p1 object 7: float is the second commonest first word", "float", second)
    check("s4 Qwen3.5-2B p1 object 7: float leads islands of 32", "34", num(b.leads[32][o]["float"]))

    a, b = grids["e1-q4b-p0"], grids["e1-q4b-p1"]
    mode_pick = lambda g, o, w: w in g.mode[o]
    rare_pick = lambda g, o, w: g.share(o, w) < 0.05
    check("s4 Qwen3.5-4B: islands of 32 led by the mode, p0 / p1", "12% / 31%",
          f"{pct(island_share([a], 32, mode_pick), 0)} / {pct(island_share([b], 32, mode_pick), 0)}")
    check("s4 Qwen3.5-4B: islands of 32 led by a word under 5% of first answers, p0 / p1", "86% / 46%",
          f"{pct(island_share([a], 32, rare_pick), 0)} / {pct(island_share([b], 32, rare_pick), 0)}")
    q0, q1 = grids["e1-q2b-p0"], grids["e1-q2b-p1"]
    check("s4 Qwen3.5-2B: islands of 32 led by the mode, p0 / p1", "64% / 52%",
          f"{pct(island_share([q0], 32, mode_pick), 0)} / {pct(island_share([q1], 32, mode_pick), 0)}")
    o = max(range(8), key=lambda o: q1.share(o, "apology"))
    check("s4 Qwen3.5-2B p1: apology's largest first-word share for one object", "80%", pct(q1.share(o, "apology"), 0))
    check("s4 Qwen3.5-2B p1: an object whose first-word mode is 'fishing'", True, any("fishing" in m for m in q1.mode))
    check("s4 Qwen3.5-4B p1: bobber leads / is said in islands of 32", "3 / 23",
          f"{num(b.leads[32][7]['bobber'])} / {b.said_in[32][7]['bobber']}")
    check("s4 Qwen3.5-4B p0: bobber leads islands of 32", "39 of 40", f"{num(a.leads[32][7]['bobber'])} of 40")
    for w, o in (("propolis", 2), ("lichen", 3)):
        check(f"s4 Qwen3.5-4B p1: islands of 32 that ever say {w}", 0, b.said_in[32][o][w])
    rare_p1 = sorted(w for o in range(8) if rare(b, 32, o) for w in b.leader[32][o])
    check("s4 Qwen3.5-4B p1: the rare leaders at n = 32", "crust, husk", ", ".join(rare_p1))

    for name, words in (("e1-gemma4e4b-p0", ("copal", "snapback")), ("e1-gemma4e4b-p1", ("husk", "stalk", "swell")),
                        ("e1-gemma4e4b-p2", ("gleam", "barkstalk"))):
        g = grids[name]
        allrare = sorted(w for o in range(g.k) if rare(g, 32, o) for w in g.leader[32][o])
        for w in words:
            check(f"s4 {LABEL[name]}: {w} is a rare (under 5%) leader at n = 32", True, w in allrare)
        note(f"{LABEL[name]}: every rare leader at n = 32: " + ", ".join(
            f"{w} ({g.first[g.find(w)][w]} first answers, leads {num(g.leads[32][g.find(w)][w])})" for w in allrare))
    gem = ("e1-gemma4e4b-p0", "e1-gemma4e4b-p1", "e1-gemma4e4b-p2")
    sets = [{(o, w) for o in range(8) if rare(grids[n], 32, o) for w in grids[n].leader[32][o]} for n in gem]
    common = sets[0] & sets[1] & sets[2]
    shared = "; ".join(f"{w} (object {o}; leads " + " / ".join(num(grids[n].leads[32][o][w]) for n in gem)
                       + " of 40, first answers " + " / ".join(str(grids[n].first[o][w]) for n in gem)
                       + " under p0 / p1 / p2)" for o, w in sorted(common))
    check("s4 result 4: gemma-4-E4B's rare leaders at n = 32 shared by all three wordings",
          "shared: snapback (object 6; leads 40 / 17 / 15.50 of 40, first answers 59 / 1 / 0 under p0 / p1 / p2)",
          "shared: " + shared if common else "none shared")
    g = grids["e1-gemma4e4b-p1"]
    for w, sh, ld in (("stalk", "1.2%", "36"), ("swell", "4.6%", "40")):
        o = g.find(w)
        check(f"s4 gemma-4-E4B p1: {w} first-word share / leads islands of 32", f"{sh} / {ld}",
              f"{pct(g.share(o, w))} / {num(g.leads[32][o][w])}")


# ---------------------------------------------------------------------------------------------------------------
def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2
            i = j + 1
        return r
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    sxy = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return sxy / math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))


def section3(grids, cases):
    head("3. The tie-break preference")
    inv = [k for k, c in cases.items() if c["invader"]]
    check("s3 cases (grid x object)", 80, len(cases))
    check("s3 the frozen W leads the most islands of 32 (by the page's rule), in cases", 80,
          sum(c["W"] in c["tied"] for c in cases.values()))
    check("s3 the frozen R is the word said most in rounds 1-5 at n = 32 other than W, in cases", 80,
          sum(c["R"] == c["frozen"]["R"] and not c["R_tie"] for c in cases.values()))
    check("s3 the frozen kind (invader / incumbent) follows from W and R, in cases", 80,
          sum(c["invader"] == (c["frozen"]["kind"] == "invader") for c in cases.values()))
    check("s3 invaders (W didn't lead rounds 1-5 at n = 32)", 39, len(inv))
    amb = [(k, c) for k, c in cases.items() if len(c["tied"]) > 1]
    note(f"{len(amb)} cases where two words lead equally many islands of 32 by the page's rule (an island tied in its "
         "last five rounds split among its tied words), so W could be either; the frozen file took one by tiebreak.py's "
         "rule (each island's leader the first met of its tied words): " + "; ".join(
             f"{LABEL[k[0]]} obj {k[1]} {'/'.join(c['tied'])} (W = {c['W']}; the other would be "
             f"{'an invader' if c['alt_invader'][0] else 'an incumbent'})" for k, c in amb))
    even = {k: c["ties"][32][3] for k, c in cases.items()}
    pref_run = {k: (e["W"] - e["R"]) / sum(e.values()) if sum(e.values()) else None for k, e in even.items()}
    won = sum(1 for k in inv if even[k]["W"] > even[k]["R"])
    check("s3 in the runs: invaders said more often than R in even tie memories at n = 32", "38 of 39",
          f"{won} of {len(inv)}")
    few = [k for k in inv if sum(even[k].values()) < 30]
    note(f"invader cases with fewer than 30 even tie memories at n = 32: {len(few)}" +
         (" (" + ", ".join(f"{LABEL[k[0]]} obj {k[1]} {sum(even[k].values())}" for k in few) + ")" if few else ""))
    for k in inv:
        if even[k]["W"] <= even[k]["R"]:
            note(f"in-run miss: {LABEL[k[0]]} obj {k[1]} {cases[k]['W']} vs {cases[k]['R']}: "
                 f"{pref_run[k]:+.2f} over {sum(even[k].values())} even ties")
    t = cases[("e1-q4b-p1", 2)]
    check("s3 crust and crumb are W and R for the 4B p1's object 2", "crust, crumb", f"{t['W']}, {t['R']}")
    shares = [t["ties"][n][2] / t["ties"][n][0] for n in (2, 8, 32)]
    note("s3 crust/crumb tie memories, share of the object's decisions at n = 2 / 8 / 32 (no longer on the page): "
         + " / ".join(pct(x, 0) for x in shares))
    note("the same over decisions with a memory (rounds 1 on): " +
         " / ".join(pct(t["ties"][n][2] / t["ties"][n][1], 1) for n in (2, 8, 32)) +
         "; over all decisions to one decimal: " + " / ".join(pct(x, 1) for x in shares))

    diff = [f"{LABEL[k[0]]} obj {k[1]} {c['frozen']['even_n']} vs {sum(even[k].values())}" for k, c in cases.items()
            if c["frozen"]["even_n"] != sum(even[k].values())
            or (c["frozen"]["even"] is not None and abs(c["frozen"]["even"] - pref_run[k]) > 1e-4)]
    check("s3 the frozen file's in-run even ties (count and preference) recomputed here, cases that differ", 0,
          f"{len(diff)}" + (f" ({'; '.join(diff)})" if diff else ""))

    pref, se, per = {}, {}, set()
    for grid in LABEL:
        cells = collections.defaultdict(dict)
        for d in jsonl(os.path.join(DATA, "tieprobe", grid + ".jsonl.gz")):
            cells[d["obj"]][d["cell"]] = d
        for o in range(8):
            c = cases[(grid, o)]
            ds, var = [], 0.0
            for cell in ("mm_WR", "mm_RW", "ff_WR", "ff_RW"):
                d = cells[o][cell]
                assert (d["W"], d["R"]) == (c["W"], c["R"]), (grid, o)
                per.add(d["per"])
                pw = Fraction(d["answers"].get(d["W"], 0), d["per"])
                pr = Fraction(d["answers"].get(d["R"], 0), d["per"])
                ds.append(pw - pr)
                var += float(pw + pr - (pw - pr) ** 2) / d["per"]      # the variance of one cell's P(W) - P(R)
            pref[(grid, o)] = sum(ds) / 4
            se[(grid, o)] = math.sqrt(var) / 4
    check("s3 probe: answers per cell, four cells per case", "100, 4", f"{'/'.join(map(str, sorted(per)))}, 4")
    neither, nonzero = collections.Counter(), {}
    for grid in LABEL:
        for d in jsonl(os.path.join(DATA, "tieprobe", grid + ".jsonl.gz")):
            neither[(grid, "other")] += d["per"] - d["answers"].get(d["W"], 0) - d["answers"].get(d["R"], 0)
            neither[(grid, "all")] += d["per"]
            k = (grid, d["obj"])
            nonzero[k] = nonzero.get(k, 0) + (d["answers"].get(d["W"], 0) != d["answers"].get(d["R"], 0))
    sh = lambda gl: sum(neither[(g, "other")] for g in gl) / sum(neither[(g, "all")] for g in gl)
    check("s3 probe answers that are neither W nor R: Gemma p0 / Gemma p2 / the 4B (both grids)", "56% / 35% / 25%",
          f"{pct(sh(['e1-gemma4e4b-p0']), 0)} / {pct(sh(['e1-gemma4e4b-p2']), 0)} / "
          f"{pct(sh(['e1-q4b-p0', 'e1-q4b-p1']), 0)}")
    inc = [k for k in cases if not cases[k]["invader"]]
    check("s3 probe: invaders preferred (pref > 0)", "34 of 39", f"{sum(pref[k] > 0 for k in inv)} of {len(inv)}")
    check("s3 probe: invaders preferred by more than two standard errors", 31,
          sum(pref[k] > 2 * se[k] for k in inv))
    check("s3 probe: incumbents preferred", "32 of 41", f"{sum(pref[k] > 0 for k in inc)} of {len(inc)}")
    check("s3 probe: incumbents preferred beyond two standard errors", 21, sum(pref[k] > 2 * se[k] for k in inc))
    by_model = collections.defaultdict(lambda: [0, 0])
    for k in inv:
        m = LABEL[k[0]].split()[0]
        by_model[m][0] += pref[k] > 0
        by_model[m][1] += 1
    check("s3 probe: invaders preferred by model", "Qwen3.5-4B 11 of 11, Llama-3.2-3B 10 of 10, gemma-4-E4B 7 of 8, "
          "Qwen3.5-2B 2 of 3, Phi-4-mini 4 of 7",
          ", ".join(f"{m} {by_model[m][0]} of {by_model[m][1]}" for m in
                    ("Qwen3.5-4B", "Llama-3.2-3B", "gemma-4-E4B", "Qwen3.5-2B", "Phi-4-mini")))
    find = lambda grid, w: next(k for k in cases if k[0] == grid and cases[k]["W"] == w)
    kb = find("e1-q4b-p0", "bobber")
    check("s3 probe: bobber's preference (standard error) / in the run", "+0.05 (0.03) / +0.33",
          f"{float(pref[kb]):+.2f} ({se[kb]:.2f}) / {pref_run[kb]:+.2f}")
    kc = find("e1-gemma4e4b-p0", "copal")
    check("s3 probe: copal's preference / cells where P(W) and P(R) differ", "+0.17 / 1",
          f"{float(pref[kc]):+.2f} / {nonzero[kc]}")
    check("s3 probe: Gemma p2 snapback / Qwen3.5-4B p1 husk", "+0.07 / +0.06",
          f"{float(pref[find('e1-gemma4e4b-p2', 'snapback')]):+.2f} / {float(pref[find('e1-q4b-p1', 'husk')]):+.2f}")
    mi, mc = sum(pref[k] for k in inv) / len(inv), sum(pref[k] for k in inc) / len(inc)
    check("s3 probe: mean preference, invaders / incumbents", "+0.34 / +0.14", f"{float(mi):+.2f} / {float(mc):+.2f}")
    a1, b1 = sum(pref[k] > 0 for k in inv), sum(pref[k] <= 0 for k in inv)
    c1, d1 = sum(pref[k] > 0 for k in inc), sum(pref[k] <= 0 for k in inc)
    check("s3 probe: Fisher's exact test, invaders against incumbents preferred (two-sided)", "0.38",
          f"{fisher_two_sided(a1, b1, c1, d1):.2f}")
    misses = sorted((k for k in inv if pref[k] <= 0), key=lambda k: pref[k])
    page_miss = {("e1-phi4mini-p0", "knot", "sorry"): "-0.67", ("e1-phi4mini-p0", "kneefloat", "amberfloat"): "-0.45",
                 ("e1-q2b-p0", "wedge", "bread"): "-0.13"}
    for k in misses:
        key = (k[0], cases[k]["W"], cases[k]["R"])
        if key in page_miss:
            check(f"s3 probe miss {LABEL[k[0]]} {key[1]} vs {key[2]}", page_miss[key], round2(pref[k]))
    named = [k for k in misses if (k[0], cases[k]["W"], cases[k]["R"]) in page_miss]
    rest = [k for k in misses if k not in named]
    check("s3 probe: the other misses, all within two standard errors", "2 within noise",
          f"{len(rest)} " + ("within noise" if all(abs(pref[k]) < 2 * se[k] for k in rest) else "not all within noise"))
    note("the other misses: " + ", ".join(f"{LABEL[k[0]]} {cases[k]['W']} vs {cases[k]['R']} {float(pref[k]):+.2f} "
                                           f"(se {se[k]:.2f})" for k in rest))
    pairs = [(float(pref[k]), pref_run[k]) for k in cases if sum(even[k].values()) >= 30]
    check("s3 probe vs run: Spearman over cases with at least 30 even tie memories", "+0.34 over 78",
          f"{spearman([p for p, _ in pairs], [r for _, r in pairs]):+.2f} over {len(pairs)}")


def fisher_two_sided(a, b, c, d):
    """Two-sided Fisher exact p for the table [[a, b], [c, d]]: the tables with the same margins at most as likely."""
    r1, c1, n = a + b, a + c, a + b + c + d
    pr = lambda x: Fraction(math.comb(c1, x) * math.comb(n - c1, r1 - x), math.comb(n, r1))
    obs = pr(a)
    return float(sum(pr(x) for x in range(max(0, r1 + c1 - n), min(r1, c1) + 1) if pr(x) <= obs))


def plain_json(path):
    return json.load(open(path, encoding="utf-8"))


# ---------------------------------------------------------------------------------------------------------------
def sign_p(wins, losses):
    n = wins + losses
    return sum(math.comb(n, i) for i in range(wins, n + 1)) / 2 ** n


def section5(objects):
    head("5. Predicting the winner for new objects")
    fit = gzip.open(os.path.join(DATA, "dyn", "e1-q4b-p1.ext.fit.json.gz")).read()
    check("s5 the weights file's SHA-256 is the one committed with the design (ea99b80)", FIT_SHA,
          hashlib.sha256(fit).hexdigest())
    fit = json.loads(fit)
    check("s5 weights fitted on e1-q4b-p1's decisions (about 380,000)", "about 380,000",
          "about 380,000" if 370_000 <= sum(fit["decisions"]) <= 390_000 else sum(fit["decisions"]))
    note(f"the fit's sizes are n = {', '.join(map(str, fit['ns']))}, {sum(fit['decisions']):,} decisions with a "
         "memory (as the page now says)")
    old = Grid("e1-q4b-p1")
    recount = sum(len(tr[t][o]) * 2 for n in fit["ns"] for tr in old.at[n] for t in range(1, len(tr)) for o in range(8))
    check("s5 decisions with a memory at the fit's sizes, counted from the traces", sum(fit["decisions"]), recount)
    check("s5 the weights' sizes and decisions (page: islands of 2, 8 and 32, 382,336 decisions)", "2, 8, 32; 382,336",
          f"{', '.join(map(str, fit['ns']))}; {sum(fit['decisions']):,}")

    def baselines(pilot, o):
        q0, early, r5 = collections.Counter(), collections.Counter(), collections.Counter()
        for tr in pilot:
            q0.update(said(tr[0][o]))
            for rnd in tr[1:6]:
                early.update(said(rnd[o]))
            r5.update(said(tr[5][o]))
        return {"first_word": first_alpha(q0), "early_leader": first_alpha(early), "round5_leader": first_alpha(r5)}

    # the retrodiction: the first ten islands of 32 (in the results file's order) are the pilot, the other 30 scored
    retro = gzjson(os.path.join(DATA, "dyn", "retro-q4b-2000.prediction.json.gz"))
    pilot, rest = old.at[32][:10], old.at[32][10:]
    hits = collections.Counter()
    bad = 0
    for ob in retro["objects"]:
        o = ob["obj"]
        bad += any(ob[k] != v for k, v in baselines(pilot, o).items())
        real = tops(leads_of(rest, o))
        hits["model"] += ob["predicted"]["32"] in real
        hits["r5"] += ob["round5_leader"] in real
        hits["early"] += ob["early_leader"] in real
        hits["first"] += ob["first_word"] in real
    check("s5 retrodiction: baselines in the file recomputed from the first ten islands of 32", 0, bad)
    check("s5 retrodiction (old grid, 30 islands of 32): the model / round-5 leader name", "7 / 5",
          f"{hits['model']} / {hits['r5']}")
    note(f"retrodiction, early leader {hits['early']}, first word {hits['first']} (prereg-fresh.md: 3 and 2)")

    seeds7 = set(objects["7"])
    fresh = [d for s in ("11", "12", "13", "14") for d in objects[s]]
    check("s5 fresh objects: 32, none of them seed 7's, none repeated", "32, 0, 0",
          f"{len(fresh)}, {sum(d in seeds7 for d in fresh)}, {len(fresh) - len(set(fresh))}")
    prereg = open(os.path.join(HERE, "prereg", "prereg-fresh.md"), encoding="utf-8").read()
    listed = re.findall(r"^\d\. (an? .*)$", prereg.split("## The fresh objects")[1], re.M)
    check("s5 the fresh objects listed in prereg-fresh.md are the generator's (data/objects.json)", True, listed == fresh)

    tot = collections.Counter()
    per_seed, disc, late, late_hit, flips, flips_hold, named_flips = [], collections.Counter(), 0, 0, 0, 0, set()
    fresh_rows = []
    for grid in FRESH:
        pred = plain_json(os.path.join(HERE, "prereg", grid + ".prediction.json"))
        rows = jsonl(os.path.join(DATA, grid, "results.jsonl.gz"))
        tr = {r["iid"]: gzjson(os.path.join(DATA, grid, "traces", r["iid"] + ".json.gz")) for r in rows}
        at = {n: [tr[r["iid"]] for r in rows if r["n"] == n] for n in (2, 32)}
        prow = jsonl(os.path.join(DATA, grid + "-pilot", "results.jsonl.gz"))
        pilot = [gzjson(os.path.join(DATA, grid + "-pilot", "traces", r["iid"] + ".json.gz")) for r in prow]
        check(f"s5 {grid}: islands at n = 2 / 32; pilot islands of 32 and their rounds",
              "40 / 40; 10 x 6", f"{len(at[2])} / {len(at[32])}; {len([r for r in prow if r['n'] == 32])} x "
                                 f"{'/'.join(sorted({str(len(t)) for t in pilot}))}")
        meta = {(r["model"], r["prompt"], r["temperature"], r["H"], r["objects_seed"]) for r in rows + prow}
        check(f"s5 {grid} and its pilot: model file, wording, temperature, memory, objects seed",
              f"Qwen3.5-4B-Q4_K_M.gguf p1 0.8 5 {grid[-2:]}", " ".join(map(str, meta.pop())) if len(meta) == 1 else meta)
        check(f"s5 {grid}: prediction file (pilot islands, simulated islands, sizes, weights)", "10 2000 [2, 32] e1-q4b-p1",
              f"{pred['pilot_islands']} {pred['reps']} {pred['ns']} {pred['weights']}")
        bad = sum(any(ob[k] != v for k, v in baselines(pilot, ob["obj"]).items()) for ob in pred["objects"])
        check(f"s5 {grid}: baselines in the prediction file recomputed from the pilot", 0, bad)
        for o in range(8):
            fw = collections.Counter(w for n in (2, 32) for t in at[n] for w in said(t[0][o]))
            ld = {n: leads_of(at[n], o) for n in (2, 32)}
            ag = collections.Counter()
            for t in at[32]:
                last = collections.Counter(said(t[-1][o]))
                w, c = max(last.items(), key=lambda x: x[1])
                if c / sum(last.values()) >= 0.8:
                    ag[w] += 1
            fresh_rows.append((grid, o, fw, ld, ag))
        seed = 0
        for ob in pred["objects"]:
            o = ob["obj"]
            real32 = tops(leads_of(at[32], o))
            real2 = tops(leads_of(at[2], o))
            h = {k: ob[k2] in real32 for k, k2 in (("r5", "round5_leader"), ("early", "early_leader"),
                                                    ("first", "first_word"))}
            h["model"] = ob["predicted"]["32"] in real32
            tot.update(h)
            seed += h["model"]
            if h["model"] != h["r5"]:
                disc["model" if h["model"] else "r5"] += 1
            if not h["early"]:
                late += 1
                late_hit += h["model"]
            if ob["predicted"]["2"] != ob["predicted"]["32"]:
                flips += 1
                if ob["predicted"]["2"] in real2 and h["model"]:
                    flips_hold += 1
                    named_flips.add((ob["predicted"]["32"], ob["predicted"]["2"]))
        per_seed.append(seed)
    check("s5 the model names the n = 32 leader (bar 21)", "26 of 32", f"{tot['model']} of 32")
    check("s5 ... by seed", "6, 5, 7, 8", ", ".join(map(str, per_seed)))
    check("s5 the word said most in round 5 names", 22, tot["r5"])
    check("s5 the word said most in rounds 1-5 names", 17, tot["early"])
    check("s5 the commonest first word names", 11, tot["first"])
    check("s5 where exactly one of the model and the round-5 leader is right: model to round-5 leader", "6 to 2",
          f"{disc['model']} to {disc['r5']}")
    check("s5 one-sided sign test p", "0.145", f"{sign_p(disc['model'], disc['r5']):.3f}")
    need = next(w for w in range(sum(disc.values()) + 1) if sign_p(w, sum(disc.values()) - w) <= 0.05)
    check(f"s5 wins needed of {sum(disc.values())} for p <= 0.05", 7, need)
    check("s5 outcome by the bar (pass / partial / not shown)", "partial",
          "not shown" if tot["model"] < 21 else "pass" if sign_p(disc["model"], disc["r5"]) <= 0.05 else "partial")
    check("s5 objects whose rounds 1-5 leader didn't lead at n = 32 / the model named", "15 / 10", f"{late} / {late_hit}")
    check("s5 predicted size flips / both sizes as predicted", "14 / 7", f"{flips} / {flips_hold}")
    for pair in (("cork", "hull"), ("nectar", "sugar"), ("stormglass", "crystal")):
        check(f"s5 size flip {pair[0]} over {pair[1]} held at both sizes", True, pair in named_flips)
    check("s5 the fresh hit rate", "0.81", f"{tot['model'] / 32:.2f}")
    nf = {sum(fw.values()) for _, _, fw, _, _ in fresh_rows}
    check("s1 fresh objects: first answers per object (n = 2 and 32)", "1,360", "/".join(f"{x:,}" for x in sorted(nf)))
    conc = {n: [r for r in fresh_rows if max(r[3][n].values()) >= 20] for n in (2, 32)}
    def is_rare(r, n):
        top = max(r[3][n].values())
        return all(r[2][w] / sum(r[2].values()) < 0.05 for w, v in r[3][n].items() if v == top)
    check("s1 fresh objects: one word leads at least 20 of 40 islands, n = 2 / 32", "8 / 23",
          f"{len(conc[2])} / {len(conc[32])}")
    check("s1 fresh objects: of those, a word under 5% of first answers, n = 2 / 32", "0 / 8",
          f"{sum(is_rare(r, 2) for r in conc[2])} / {sum(is_rare(r, 32) for r in conc[32])}")
    for grid, o, w, page_v in (("e1-q4b-p1-s11", 4, "pine", "7 / 39 / 37"), ("e1-q4b-p1-s12", 7, "amber", "24 / 39 / 39")):
        r = next(x for x in fresh_rows if x[0] == grid and x[1] == o)
        check(f"s1 fresh {grid} object {o}: {w} first answers / islands of 32 led / agreed", page_v,
              f"{r[2][w]} / {num(r[3][32][w])} / {r[4][w]}")
    r = next(x for x in fresh_rows if x[0] == "e1-q4b-p1-s12" and x[1] == 4)
    check("s5 fern over moss at n = 32 (seed 12, object 4), islands led", "20 / 19",
          f"{num(r[3][32]['fern'])} / {num(r[3][32]['moss'])}")
    check("s5 the retrodiction's upper rate (7 of 8)", "0.88", f"{7 / 8:.2f}")


# ---------------------------------------------------------------------------------------------------------------
CELLS = {  # cond.py's cells for a pair (X, Y), as memories (speaker's word, partner's word), oldest first
    "adoptX": lambda X, Y: [(X, Y)] * 3, "adoptY": lambda X, Y: [(Y, X)] * 3,
    "mixedXY": lambda X, Y: [(X, X), (X, Y), (Y, Y)], "mixedYX": lambda X, Y: [(Y, Y), (Y, X), (X, X)]}
NAMES_AB = {"adoptX": "adoptA", "adoptY": "adoptB", "mixedXY": "mixedAB", "mixedYX": "mixedBA"}


def dominance(cells, obj, A, B):
    """'B', 'A' or 'neither': a word dominates if it's the likelier next answer in all four deciding cells."""
    wins = collections.Counter()
    for cell in CELLS:
        ans = cells[(obj, NAMES_AB[cell])]["answers"]
        a, b = ans.get(A, 0), ans.get(B, 0)
        wins["A" if a > b else "B" if b > a else "="] += 1
    return "B" if wins["B"] == 4 else "A" if wins["A"] == 4 else "neither"


def didnt_work(grids):
    head("What didn't work")
    # the 2B: five sets under each wording, B dominating A against B taking over the islands of 32 it is said in
    agree = 0
    for name in ("e1-q2b-p0", "e1-q2b-p1"):
        g = grids[name]
        cond = jsonl(os.path.join(DATA, name + "-cond", "cond.jsonl.gz"))
        cells = {(d["obj"], d["cond"]): d for d in cond}
        sets = sorted({(d["obj"], d["A"], d["B"]) for d in cond})
        for o, A, B in sets:
            v = dominance(cells, o, A, B)
            la = g.leads[32][o][B] / g.said_in[32][o][B] if g.said_in[32][o][B] else 0
            takes = la >= 0.5
            agree += (v == "B") == takes and (takes or la < 0.2)
            note(f"{LABEL[name]} obj {o} {B} vs {A}: {v} dominates; {B} leads {num(g.leads[32][o][B])} of the "
                 f"{g.said_in[32][o][B]} islands of 32 it is said in")
    check("wdw Qwen3.5-2B: cases where B dominating A goes with B taking over (leads >= 0.5 of the big islands it's "
          "said in; < 0.2 if not)", "10 of 10", f"{agree} of 10")

    cond = jsonl(os.path.join(DATA, "e1-q4b-p1-own-cond", "cond.jsonl.gz"))
    cells = {(d["obj"], d["cond"]): d for d in cond}
    expect = {(2, "amber", "crust"): "B", (7, "float", "drifter"): "B", (5, "shell", "husk"): "B",
              (0, "drift", "strand"): "B", (3, "knot", "moss"): "not B", (4, "drift", "driftwood"): "not B"}
    held = 0
    for (o, A, B), e in expect.items():
        v = dominance(cells, o, A, B)
        held += (v == "B") if e == "B" else (v != "B")
        note(f"Qwen3.5-4B p1 own words, obj {o} {B} vs {A}: {v} dominates (predicted: {e})")
    check("wdw Qwen3.5-4B p1, its own words: predictions of the dominance rule that held", "4 of 6", f"{held} of 6")
    b = grids["e1-q4b-p1"]
    check("wdw Qwen3.5-4B p1: crust leads islands of 32 / amber is the mode / crust dominates amber", "24 / amber / no",
          f"{num(b.leads[32][2]['crust'])} / {'/'.join(b.mode[2])} / "
          f"{'yes' if dominance(cells, 2, 'amber', 'crust') == 'B' else 'no'}")
    hb = cells[(2, "holdB")]
    four = [c for c in ("adoptA", "adoptB", "mixedAB", "mixedBA") if (2, c) in cells
            and {cells[(2, c)].get("A"), cells[(2, c)].get("B")} == {"crust", "crumb"}]
    check("wdw 'a pairing the rule's four cells never tested': adopt or mixed cells with crust against crumb", 0,
          len(four))
    if (hb["B"], hb["C"]) == ("crust", "crumb"):
        note(f"one other cell has them: holdB, a crust speaker after three failed games against crumb, says crust "
             f"{hb['answers'].get('crust', 0)}, crumb {hb['answers'].get('crumb', 0)} of {hb['per']}")
    check("wdw Qwen3.5-4B p1: islands of 32 that say caulk / propolis / lichen", "2 / 0 / 0",
          f"{b.said_in[32][1]['caulk']} / {b.said_in[32][2]['propolis']} / {b.said_in[32][3]['lichen']}")
    bob = b.leads[32][7]["bobber"] / b.said_in[32][7]["bobber"]
    snake = b.leads[32][0]["snake"] / b.said_in[32][0]["snake"] if b.said_in[32][0]["snake"] else 0
    check("wdw the pre-grid test's two scorable cases held (bobber and snake lead < 0.2 of the big islands they're said "
          "in; knot leads at least as many as snake)", "2 held",
          f"{(bob < 0.2) + (snake < 0.2 and b.leads[32][0]['knot'] >= b.leads[32][0]['snake'])} held")
    note(f"bobber {num(b.leads[32][7]['bobber'])}/{b.said_in[32][7]['bobber']}, snake {num(b.leads[32][0]['snake'])}/"
         f"{b.said_in[32][0]['snake']}, knot leads {num(b.leads[32][0]['knot'])}")
    t = next(t for t in range(1, 30) if b.by_round[t]["crust"] > b.by_round[t]["crumb"]
             and all(b.by_round[u]["crust"] > b.by_round[u]["crumb"] for u in range(t, 30)))
    check("wdw crust passes crumb (pooled over the 40 islands of 32 of the 4B p1, ahead from then on) at round",
          "about 17", f"about {t}" if abs(t - 17) <= 1 else t)
    sh = lambda w, r: b.by_round[r][w] / sum(b.by_round[r].values())
    note("object 2 at n = 32, pooled shares by round 0 / 1 / 5 / 10 / 17 / 29: " + "; ".join(
        f"{w} " + " / ".join(f"{sh(w, r):.2f}" for r in (0, 1, 5, 10, 17, 29)) for w in ("amber", "crumb", "crust")))
    rows = jsonl(os.path.join(DATA, "e1-q4b-p1-own-invasion", "results.jsonl.gz"))
    out = collections.defaultdict(collections.Counter)
    for d in rows:
        last = collections.Counter(d["counts"][-1])
        top, k = max(last.items(), key=lambda t: t[1])
        out[(d["obj"], d["R"], d["M"])]["M" if k / sum(last.values()) >= 0.8 and top == d["M"] else
                                         "R" if k / sum(last.values()) >= 0.8 and top == d["R"] else "other"] += 1
    check("wdw p1 intervention: unchallenged settled islands of 8 that hold (amber, knot)", "60 of 60",
          f"{out[(2, 'amber', 'amber')]['M'] + out[(3, 'knot', 'knot')]['M']} of "
          f"{sum(out[(2, 'amber', 'amber')].values()) + sum(out[(3, 'knot', 'knot')].values())}")
    wins = {M: out[(o, R, M)]["M"] for o, R, M in ((2, "amber", "crust"), (5, "shell", "husk"), (7, "float", "drifter"))}
    check("wdw p1 intervention: one speaker of a p1 winner (crust, husk, drifter) takes over, of 30", "0 to 11 (crust 0)",
          f"{min(wins.values())} to {max(wins.values())} (crust {wins['crust']})")
    rev = {(o, R, M): c["M"] for (o, R, M), c in out.items() if R != M and (o, M, R) in out and R in ("crust", "husk", "drifter", "strand")}
    check("wdw p1 intervention: the reverse pairs (a p1 winner's island, one speaker of the old word), takeovers",
          "0 of 30 each", ", ".join(sorted({f"{c} of 30" for c in rev.values()})) + (" each" if len(set(rev.values())) == 1 else ""))
    check("wdw p1 intervention: strand takes over a drift island, of 30", 3, out[(0, "drift", "strand")]["M"])
    note("p1 intervention, M takes over of 30: " + ", ".join(f"{R} <- {M} {c['M']}" for (o, R, M), c in sorted(out.items())
                                                            if R != M))
    for f, what, page_v in (
            ("20261119-125826-dyn-probe-e1-q4b-p1.log", "probe strengths, Qwen3.5-4B p1", 3),
            ("20261119-125826-dyn-probe-e1-llama3b-p0-t04.log", "probe strengths, Llama-3.2-3B T0.4", 3),
            ("20261120-132245-dyn-pilot-e1-q4b-p1.log", "pilot strengths, Qwen3.5-4B p1", 7),
            ("20261120-132245-dyn-pilot-e1-llama3b-p0-t04.log", "pilot strengths, Llama-3.2-3B T0.4", 5),
            ("20261120-132457-dyn-pilot-n28-e1-q4b-p1.log", "pilot strengths with b, g fitted on n = 2 and 8 only, "
             "Qwen3.5-4B p1 (s5's 0.75)", 6)):
        with gzip.open(os.path.join(HERE, "logs", f + ".gz"), "rt", encoding="utf-8") as fh:
            text = fh.read()
        m = re.search(r"named by: (\{.*?\}) of 8", text)
        got = ast.literal_eval(m.group(1))["model"] if m else None
        check(f"wdw [read from its job log, not recomputed] dynamics model with {what}: n = 32 leaders of 8 named",
              page_v, got)


# ---------------------------------------------------------------------------------------------------------------
def limits(grids, objects):
    head("Limits")
    check("limits seed 7's objects used as a fishing float", 3,
          sum("used as a fishing float" in d for d in objects["7"]))
    b = grids["e1-q4b-p1"]
    check("limits Qwen3.5-4B p1: islands of 32 led (last five rounds) by drift or drifter on objects 0, 4 and 7",
          "17 of 40", f"{b.floats5} of 40")
    note(f"by the last round's top word alone it is {b.floats} of 40")
    check("limits the fishing-float objects are 0, 4 and 7", "0, 4, 7",
          ", ".join(str(i) for i, d in enumerate(objects["7"]) if "fishing float" in d))


def early_switch():
    """The early stop asks for full agreement in each of three rounds running, not on one word (Limits). Over the ten
    grids and the four fresh-object grids: the islands that stopped before their last round with some object's word
    changing within those three rounds; the page's figures for pairs in the ten grids, as run, with those
    island-objects counted by the word they stopped on, and counted for no word (their part goes to no word; the 40
    pairs and the 3,200 stay the denominators); section 2's islands; and, for pairs, what followed three rounds on one
    word where the pair played on. That no other figure moves is mask_early_stops.py's to show."""
    head("Limits: stopping on three rounds of full agreement whose word changed")
    ten = [g[0] for g in GRIDS]
    pairs = pair_objs = big = 0
    hit = {}                                                # (grid, iid) -> (objects whose word changed, their words)
    first = collections.defaultdict(collections.Counter)    # (grid, o) -> first answers, all sizes (the ten grids)
    counts = {k: collections.defaultdict(collections.Counter) for k in ("as run", "last word", "no word")}
    after = collections.defaultdict(collections.Counter)    # grid -> pairs stopped early; three rounds on one word
    for grid in ten + FRESH:
        for r in jsonl(os.path.join(DATA, grid, "results.jsonl.gz")):
            tr = gzjson(os.path.join(DATA, grid, "traces", r["iid"] + ".json.gz"))
            k = len(tr[0])
            early = len(tr) < r["rounds"]
            changed = [o for o in range(k) if early and len({w for rnd in tr[-3:] for w in said(rnd[o])}) > 1]
            if grid in ten:
                for o in range(k):
                    first[(grid, o)].update(said(tr[0][o]))
            if r["n"] != 2:
                big += bool(changed)
                continue
            pairs += 1
            pair_objs += k
            after[grid]["stopped early"] += early
            if changed:
                hit[(grid, r["iid"])] = (changed, [[sorted(set(said(rnd[o]))) for rnd in tr[-3:]] for o in changed])
            for o in range(k):
                one = [set(said(rnd[o])) for rnd in tr]
                t = next((t for t in range(2, len(tr)) if len(one[t]) == 1 and one[t - 2] == one[t - 1] == one[t]),
                         None)
                if t is not None and len(tr) - 1 - t >= 5:
                    after[grid]["played on"] += 1
                    after[grid]["left"] += island_leaders(tr, o) != sorted(one[t])
            if grid not in ten:
                continue
            for o in range(k):
                tied = island_leaders(tr, o)
                for w in tied:
                    counts["as run"][(grid, o)][w] += Fraction(1, len(tied))
                if o in changed:
                    counts["last word"][(grid, o)][next(iter(set(said(tr[-1][o]))))] += 1
                    counts["no word"][(grid, o)]
                else:
                    for w in tied:
                        counts["last word"][(grid, o)][w] += Fraction(1, len(tied))
                        counts["no word"][(grid, o)][w] += Fraction(1, len(tied))
    n_obj = sum(len(v[0]) for v in hit.values())
    check("limits pair islands and their objects, over the fourteen grids", "560 / 4,480", f"{pairs} / {pair_objs:,}")
    check("limits pair-objects that stopped on three agreeing rounds whose word changed (in how many pairs)",
          "36 (33)", f"{n_obj} ({len(hit)})")
    check("limits islands of 4 or more agents that did", 0, big)
    ways = ("as run", "last word", "no word")
    lead20 = [sum(1 for c in counts[k].values() if c and max(c.values()) >= 20) for k in ways]
    check("limits result 1's pairs, one word leading at least 20 of 40: as run / those objects counted by the word "
          "they stopped on / counted for no word", "26 / 26 / 25", " / ".join(map(str, lead20)))
    o = next(o for o in range(8) if counts["as run"][("e1-q2b-p1", o)]["apology"] == 20)
    in_it = [ws for (grid, iid), (objs, wl) in hit.items() if grid == "e1-q2b-p1"
             for ob, ws in zip(objs, wl) if ob == o]
    check("limits Qwen3.5-2B p1: apology's pairs, and the words of each such pair's last three rounds",
          "20; knot, apology, apology", f"{counts['as run'][('e1-q2b-p1', o)]['apology']}; " +
          " | ".join(", ".join("/".join(x) for x in ws) for ws in in_it))
    share = lambda key, w: Fraction(first[key][w], sum(first[key].values()))
    den = sum(sum(c.values()) for c in counts["as run"].values())
    check("limits section 1's pair island-objects, the ten grids", "3,200",
          f"{den.numerator:,}" if den.denominator == 1 else num(den))
    for label, pick, page_v in (
            ("the first-word mode", lambda key, w: first[key][w] == max(first[key].values()), "29% / 29% / 29%"),
            ("a word under 5% of first answers", lambda key, w: share(key, w) < Fraction(1, 20), "52% / 52% / 51%"),
            ("a word under 1%", lambda key, w: share(key, w) < Fraction(1, 100), "32% / 32% / 32%")):
        part = [sum(v for key, c in counts[k].items() for w, v in c.items() if pick(key, w)) / den for k in ways]
        check(f"limits section 1, pairs led by {label}: as run / by the word stopped on / for no word", page_v,
              " / ".join(pct(x, 0) for x in part))
        if label.startswith("a word under 5%"):
            check(f"limits section 1, pairs led by {label}, to a tenth: as run / counted for no word",
                  "51.6% / 51.2%", f"{pct(part[0])} / {pct(part[2])}")
    note("each such pair, its grid, and the words of its changed objects' last three rounds: " + "; ".join(
        f"{LABEL.get(g, g)} {iid}: " + " / ".join(", ".join("/".join(x) for x in ws) for ws in wl)
        for (g, iid), (objs, wl) in sorted(hit.items())))

    inv = [r for g in ("e1-q4b-p0-invasion", "e1-q4b-p1-own-invasion")
           for r in jsonl(os.path.join(DATA, g, "results.jsonl.gz"))]
    stops = [r for r in inv if r["rounds_run"] < 30]
    unanimous = [r for r in stops if all(len(c) == 1 for c in r["counts"][-3:])]
    moved = [r for r in unanimous if len({w for c in r["counts"][-3:] for w in c}) > 1]
    check("limits section 2's islands: how many / stopped before round 30 / of those, on three unanimous rounds / "
          "whose word changed", "910 / 649 / 649 / 0", f"{len(inv)} / {len(stops)} / {len(unanimous)} / {len(moved)}")

    tot = sum(after.values(), collections.Counter())
    check("limits pair-objects with three rounds on one word and five or more rounds after: ended on another word or "
          "a tie, of how many (fourteen grids)", "205 of 3,528", f"{tot['left']} of {tot['played on']:,}")
    for grid, page_v in (("e1-q4b-p1", "0 of 240"), ("e1-phi4mini-p0", "62 of 259")):
        check(f"limits {LABEL[grid]}: of those, ended on another word or a tie", page_v,
              f"{after[grid]['left']} of {after[grid]['played on']}")
    check("limits Phi-4-mini p0: pairs that stopped early (of 40)", 1, after["e1-phi4mini-p0"]["stopped early"])
    most = [g for g in ten + FRESH if after[g]["stopped early"] > 20]
    worst = max(most, key=lambda g: Fraction(after[g]["left"], after[g]["played on"]))
    check("limits in the grids where most pairs stopped early, the most that ended on another word or a tie",
          "13 of 246 (Llama-3.2-3B p0 T0.4)",
          f"{after[worst]['left']} of {after[worst]['played on']} ({LABEL.get(worst, worst)})")
    check("limits Qwen3.5-2B p0 / p1: pairs that stopped early (of 40); ended on another word or a tie, of how many",
          "16 / 14; 20 / 33 of 286 / 286", f"{after['e1-q2b-p0']['stopped early']} / "
          f"{after['e1-q2b-p1']['stopped early']}; {after['e1-q2b-p0']['left']} / {after['e1-q2b-p1']['left']} of "
          f"{after['e1-q2b-p0']['played on']} / {after['e1-q2b-p1']['played on']}")
    note("by grid, pairs stopped early (of 40) and, after three rounds on one word with five or more to follow, "
         "ended on another word or a tie: " + "; ".join(
             f"{LABEL.get(g, g)} {after[g]['stopped early']}, {after[g]['left']} of {after[g]['played on']}"
             for g in ten + FRESH))


# ---------------------------------------------------------------------------------------------------------------
def tie_frequency(cases):
    head("Tie memories by size, every grid and object (W and R as in section 3)")
    note("share of all speaking decisions about the object whose memory mentions W and R equally often, both at "
         "least once (round 0 included; a memory then is empty). Per grid, pooled over its 8 objects:")
    by_model = collections.defaultdict(lambda: collections.Counter())
    pooled = collections.Counter()
    for grid, label in LABEL.items():
        c = collections.Counter()
        for o in range(8):
            for n in (2, 8, 32):
                n_all, n_mem, n_tie, _ = cases[(grid, o)]["ties"][n]
                c[(n, "all")] += n_all
                c[(n, "tie")] += n_tie
        model = label.split()[0]
        by_model[model].update(c)
        pooled.update(c)
        note(f"  {label:22s} " + "  ".join(f"n = {n}: {pct(c[(n, 'tie')] / c[(n, 'all')])}" for n in (2, 8, 32)))
    note("by model:")
    for model, c in by_model.items():
        note(f"  {model:22s} " + "  ".join(f"n = {n}: {pct(c[(n, 'tie')] / c[(n, 'all')])}" for n in (2, 8, 32)))
    note(f"  {'pooled (all ten grids)':22s} " + "  ".join(
        f"n = {n}: {pct(pooled[(n, 'tie')] / pooled[(n, 'all')])}" for n in (2, 8, 32)))
    note("tie memories pooled over the 80 cases, n = 2 / 8 / 32 (no longer on the page: with W and R from the islands "
         "of 32 for every size, this mostly measures that): " +
         " / ".join(pct(pooled[(n, 'tie')] / pooled[(n, 'all')]) for n in (2, 8, 32)))
    at32 = {m: c[(32, "tie")] / c[(32, "all")] for m, c in by_model.items()}
    lo, hi = min(at32, key=at32.get), max(at32, key=at32.get)
    note(f"tie memories at n = 32 by model, lowest and highest: {lo} {pct(at32[lo])}, {hi} {pct(at32[hi])}")
    per = {n: sorted(cases[k]["ties"][n][2] / cases[k]["ties"][n][0] for k in cases) for n in (2, 8, 32)}
    note("over the 80 cases: median " + ", ".join(f"n = {n} {pct(per[n][40])}" for n in (2, 8, 32)) +
         "; cases with a larger share at n = 32 than at n = 2: " +
         str(sum(1 for k in cases if cases[k]["ties"][32][2] / cases[k]["ties"][32][0] >
                 cases[k]["ties"][2][2] / cases[k]["ties"][2][0])) + " of 80")


# ---------------------------------------------------------------------------------------------------------------
UNCHECKED = """\
- The game as the code plays it: the payoffs (+100 / -50), the memory of five games shown oldest first, the random
  pairing, the grammar, the server and its settings (code/naming.py, llm.py; the traces record the words and pairs,
  checked above, not the prompts or payoffs). Thinking off is checked above only for Gemma's template, the one that
  turns it on by default; for the others it rests on llm.py's request.
- The llama.cpp build (11910) and that the GGUFs are the ones that ran: the README gives their names, sizes and
  SHA-256 as found on the machine; nothing in the runs records them beyond the file names.
- That the seven tests in the page's table were written down and committed before they ran (the private
  repository's commit order and dates), that the first intervention's expectation was in the script beforehand, and that Claude Fable 5.2 reviewed the fresh-object design.
- Section 5's model, as the page describes it (the features of a speaker's choice, b, g and theta): reading
  code/dyn.py. Its fit and simulations need numpy and torch: the predictions and fits are here as files and checked
  against the traces, but rerunning them is `dyn.py` (README), and the probe-strength and pilot-strength
  retrodictions above are read from their job logs, not recomputed.
- Under neutral drift a single mutant takes over with chance 1/n (1 in 8 here): population genetics, not data.
- Model sizes (2 to 4 billion parameters), the related work and the claim that no naming-game study of LLM
  populations has agents coin the names: outside sources.
- That GPU batching makes a rerun a new sample rather than a copy: a property of the engine, not tested here.
- The 60-round run in Limits: not in this folder.
- That the game's code now stops only on three rounds agreeing on one word (Limits): the code here is the code
  that ran.
- The dates of the work (2026-10-26 to 2026-11-25) and who did it."""


def summary():
    print(f"\n== Summary\n{tally['ok']} ok, {tally['mismatch']} mismatches")
    for m in mismatches:
        print("  MISMATCH " + m)
    print("\n== Not checked here (nothing in this folder can check it)\n" + UNCHECKED)


if __name__ == "__main__":
    main()
