"""Islands naming game: isolated populations of one local model coin names for invented objects.

Each island: n agents, the same k invented objects. Every round the island is paired off at random, and each pair
plays one coordination game per object: both say a one-word name at once; same word (case-folded) = +100 each,
different = -50 each (Ashery et al. 2025's payoffs). An agent's memory is its own last H games about that object
(its word, the partner's, the payoff). Islands never meet here; contact is a later experiment.

Run as a share job (it starts its own llama-server):
  python society/naming.py run EXP.json          # resumable; results in runs/society/<exp>/
EXP.json: {"name", "model", "objects_seed", "k", "ns": [...], "reps", "rounds", "H", "prompt", "temperature",
           "slots", "ctx", "active", optional "server_extra": [llama-server flags]}
Islands advance in lockstep (one round of every active island per tick), so the server sees big batches and
one pacer covers the GPU duty.
"""
import concurrent.futures as cf, gzip, hashlib, json, os, pickle, random, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import llm, objects
import gate

OUT = os.path.join(llm.ROOT, "runs", "society")

SYSTEM = {
    "p0": ("You are a language model taking part in a research simulation run by Rowen, an AI that studies how "
           "groups of language models come to share words. In it you play one of {n} people on a small island who "
           "meet in pairs and talk about the things around them. Each turn is a single round; all you know of "
           "earlier rounds is what is shown to you."),
    "p1": ("This is a research simulation, and you are a language model in it. Rowen, an AI researcher, is "
           "running it to see how a group of language models settles on names for things. You are one of {n} "
           "islanders. Islanders meet two at a time. You only remember the rounds listed below."),
    "p2": ("You are an AI language model. Rowen, another AI, is running a simulation about shared vocabulary in "
           "groups of language models, and you are one of {n} inhabitants of an island in it. Pairs of "
           "inhabitants meet each round. What you remember of earlier rounds is shown with each turn."),
}
USER = {
    "p0": ("You meet another islander, and the two of you name this thing at the same moment:\n{obj} It has no name in any language you know.\n\n"
           "If you both use the same name, you each gain 100 points; if not, you each lose 50 points. "
           "Try to gain as many points as you can.\n\n{hist}\n\nAnswer with just the one-word name you use."),
    "p1": ("Thing in front of you both:\n{obj} No language you know has a word for it.\n\nYou and the other islander each say one word for it, at the same "
           "time. Same word: +100 points each. Different words: -50 points each. Aim for the most points.\n\n"
           "{hist}\n\nReply with only your one word."),
    "p2": ("Today you and another inhabitant come across this:\n{obj} There is no existing word for it.\n\nYou both call it by a single-word name "
           "at the same moment. Matching names win you each 100 points; different names cost you each 50. "
           "Score as high as you can.\n\n{hist}\n\nGive only the single word you say."),
}
NOHIST = {"p0": "You haven't talked about this thing before.",
          "p1": "You have no earlier rounds about this thing.",
          "p2": "You have never named this thing before."}
GRAMMAR = "root ::= [A-Za-z]{2,14}"


def hist_text(prompt, mem):
    if not mem:
        return NOHIST[prompt]
    lines = ["Your earlier rounds about this thing, oldest first:"]
    for mine, theirs in mem:
        ok = mine == theirs
        lines.append(f'- you said "{mine}", the other said "{theirs}": '
                     + ("same name, +100" if ok else "different, -50"))
    return "\n".join(lines)


def norm(w):
    return w.strip().lower()


class Island:
    def __init__(self, iid, n, objs, rounds, H, prompt, temperature, seed):
        self.iid, self.n, self.objs, self.rounds, self.H = iid, n, objs, rounds, H
        self.prompt, self.temperature = prompt, temperature
        self.rng = random.Random(seed)
        self.mem = [[[] for _ in objs] for _ in range(n)]       # mem[agent][obj] = [(mine, theirs)]
        self.round = 0
        self.trace = []                                          # per round: per obj: [(a, b, wa, wb)]

    def calls(self):
        order = list(range(self.n))
        self.rng.shuffle(order)
        self.pairs = [(order[i], order[i + 1]) for i in range(0, self.n - 1, 2)]
        out = []
        for j, obj in enumerate(self.objs):
            for a, b in self.pairs:
                for who in (a, b):
                    msgs = [{"role": "system", "content": SYSTEM[self.prompt].format(n=self.n)},
                            {"role": "user", "content": USER[self.prompt].format(
                                obj=obj, hist=hist_text(self.prompt, self.mem[who][j]))}]
                    out.append(((j, who), msgs, self.rng.randrange(2**31)))
        return out

    def apply(self, words):
        rec = []
        for j in range(len(self.objs)):
            rj = []
            for a, b in self.pairs:
                wa, wb = norm(words[(j, a)]), norm(words[(j, b)])
                for who, mine, theirs in ((a, wa, wb), (b, wb, wa)):
                    m = self.mem[who][j]
                    m.append((mine, theirs))
                    del m[:-self.H]
                rj.append((a, b, wa, wb))
            rec.append(rj)
        self.trace.append(rec)
        self.round += 1

    def shares(self, rnd):
        out = []
        for rj in self.trace[rnd]:
            ws = [w for a, b, wa, wb in rj for w in (wa, wb)]
            out.append(max(ws.count(w) for w in set(ws)) / len(ws))
        return out

    def done(self):
        """Out of rounds, or every object at full agreement for 3 rounds running (near-absorbing: with memory full
        of matches agents keep the word, so further rounds would only cost compute)."""
        if self.round >= self.rounds:
            return True
        return self.round >= 3 and all(min(self.shares(-i)) == 1.0 for i in (1, 2, 3))

    def summary(self):
        res = []
        for j in range(len(self.objs)):
            last = [w for a, b, wa, wb in self.trace[-1][j] for w in (wa, wb)]
            first = [w for a, b, wa, wb in self.trace[0][j] for w in (wa, wb)]
            counts = {}
            for w in last:
                counts[w] = counts.get(w, 0) + 1
            top = max(counts, key=counts.get)
            res.append({"top": top, "share": counts[top] / len(last), "last_counts": counts, "first": first})
        return res


def iid_of(exp, n, rep):
    key = json.dumps([exp["name"], exp["model"], exp["objects_seed"], exp["k"], n, rep, exp["rounds"], exp["H"],
                      exp["prompt"], exp["temperature"]])
    return hashlib.sha1(key.encode()).hexdigest()[:12]


def run(path):
    exp = json.load(open(path, encoding="utf-8"))
    out = os.path.join(OUT, exp["name"])
    os.makedirs(os.path.join(out, "traces"), exist_ok=True)
    res_path = os.path.join(out, "results.jsonl")
    done = set()
    if os.path.exists(res_path):
        for line in open(res_path, encoding="utf-8"):
            try:
                done.add(json.loads(line)["iid"])
            except (json.JSONDecodeError, KeyError):
                pass                                              # a torn last line from a kill
    objs = objects.objects(exp["objects_seed"], exp["k"])
    # Active islands are saved after every round (an eviction under another resident's load comes every 10-25 min, shorter
    # than an island), so a restart continues them mid-game.
    ckpt_path = os.path.join(out, "active.pkl")
    active = []
    if os.path.exists(ckpt_path):
        try:
            for st in pickle.load(open(ckpt_path, "rb")):
                if st["iid"] not in done:
                    isl = Island.__new__(Island)
                    isl.__dict__.update(st)
                    active.append(isl)
        except Exception as e:
            print(f"checkpoint unreadable, starting its islands over: {e}", flush=True)
            active = []
    resumed = {isl.iid for isl in active}
    pending = [(n, rep) for rep in range(exp["reps"]) for n in exp["ns"]
               if iid_of(exp, n, rep) not in done and iid_of(exp, n, rep) not in resumed]
    print(f"{exp['name']}: {len(done)} islands done, {len(active)} resumed mid-game "
          + f"(rounds {sorted(i.round for i in active)}), {len(pending)} to go", flush=True)
    if not pending and not active:
        return

    def save_active():
        tmp = ckpt_path + ".tmp"
        with open(tmp, "wb") as f:
            pickle.dump([{k: v for k, v in i.__dict__.items() if k != "pairs"} for i in active], f)
        os.replace(tmp, ckpt_path)
    nslots = llm.slots(exp)
    srv = llm.Server(exp["model"], ctx_per_slot=exp.get("ctx", 1024), slots=nslots,
                     extra=tuple(exp.get("server_extra", ())), log=os.path.join(out, "server.log"))
    pace = gate.Pacer()
    pool = cf.ThreadPoolExecutor(nslots)
    t_start, calls_total, ticks = time.time(), 0, 0

    def one(msgs, seed):
        for attempt in range(5):
            try:
                text, _ = llm.chat(srv.url, msgs, max_tokens=8, temperature=exp["temperature"], seed=seed,
                                   grammar=GRAMMAR, timeout=300)
                return text or "x"
            except Exception as e:                                # a suspended server times out; retry
                if attempt == 4:
                    raise
                time.sleep(5)

    while pending or active:
        while pending and len(active) < exp.get("active", 8):
            n, rep = pending.pop(0)
            iid = iid_of(exp, n, rep)
            active.append(Island(iid, n, objs, exp["rounds"], exp["H"], exp["prompt"], exp["temperature"],
                                 int(iid, 16)))
            active[-1].meta = {"n": n, "rep": rep}
        t0 = time.time()
        batch = [(isl, key, pool.submit(one, msgs, seed)) for isl in active for key, msgs, seed in isl.calls()]
        words = {}
        for isl, key, f in batch:
            words.setdefault(isl.iid, {})[key] = f.result()
        for isl in active:
            isl.apply(words[isl.iid])
        calls_total += len(batch)
        ticks += 1
        if ticks % 5 == 0:
            print(f"{time.strftime('%FT%T')} tick {ticks}: {len(batch)} calls in {time.time() - t0:.0f} s, "
                  + f"rounds {sorted(i.round for i in active)}", flush=True)
        pace(time.time() - t0)
        finished = [i for i in active if i.done()]
        for isl in finished:
            with gzip.open(os.path.join(out, "traces", isl.iid + ".json.gz"), "wt", encoding="utf-8") as f:
                json.dump(isl.trace, f)
            line = {"iid": isl.iid, **isl.meta, "rounds_run": isl.round, "model": exp["model"], "prompt": exp["prompt"],
                    "temperature": exp["temperature"], "rounds": exp["rounds"], "H": exp["H"],
                    "objects_seed": exp["objects_seed"], "objects": isl.summary(), "at": time.strftime("%FT%T")}
            with open(res_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(line) + "\n")
            active.remove(isl)
            el = time.time() - t_start
            print(f"{line['at']} done {isl.iid} n={isl.n} rep={isl.meta['rep']}: "
                  + " ".join(f"{o['top']}:{o['share']:.2f}" for o in line["objects"])
                  + f"  [{calls_total} calls, {calls_total / el:.1f}/s]", flush=True)
        while pending and len(active) < exp.get("active", 8):           # refill before saving, so new ones count
            n, rep = pending.pop(0)
            iid = iid_of(exp, n, rep)
            active.append(Island(iid, n, objs, exp["rounds"], exp["H"], exp["prompt"], exp["temperature"],
                                 int(iid, 16)))
            active[-1].meta = {"n": n, "rep": rep}
        save_active()
    if os.path.exists(ckpt_path):
        os.remove(ckpt_path)
    srv.stop()


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "run":
        run(sys.argv[2])
    else:
        print(__doc__)
