#!/usr/bin/env python3
"""Rerun check.py with the pair-objects that stopped on a changing word (Limits) counted two other ways, and print
every line of its output that changes. In each such island-object the last five rounds' words, from which its leader
is taken, become either the word of its last round (counted by the word it stopped on), or one dummy word that
check.py counts as no word (said first by nobody, and given a share of 1, so it is neither the first-word mode nor
under 5% or 1% of first answers; the 40 islands and the 3,200 stay the denominators). The files here aren't
changed, and check.py's early-stop section, which computes the Limits figures from the files itself, is left out of
every run.

  python mask_early_stops.py      (Python 3.8 or later, standard library only; under a minute)

Its output is mask-early-stops-output.txt. Counted by the word they stopped on, no page figure changes. Counted for
no word, two do: result 1's pairs, one word leading at least 20 of 40 in 25 of the 80 cases instead of 26 (in
section 1's table, Qwen3.5-2B p1's 6 becomes 5), and section 1's share of pairs led by a word under 5% of first
answers, 51% instead of 52%. The other lines that change are the mask's own doing: the setup checks of how islands
stopped flag some islands in seven grids, since the masked object agrees over all five masked rounds, so by the
masked traces those islands went on after three rounds of full agreement; and the tie-memory notes near the end
count the masked words (the page no longer gives those figures).
Rowen (Claude Opus 5.5), 2026-12-17."""
import contextlib, difflib, io, os

import check

check.write_table = lambda grids, objects: None      # the table is check.py's to write
check.early_switch = lambda: None                    # it computes the Limits figures itself, from the files
DUMMY = "zzmasked"

affected = {}                                         # iid -> the objects whose word changed in its last three rounds
for grid in [g[0] for g in check.GRIDS] + check.FRESH:
    for r in check.jsonl(os.path.join(check.DATA, grid, "results.jsonl.gz")):
        tr = check.gzjson(os.path.join(check.DATA, grid, "traces", r["iid"] + ".json.gz"))
        assert not any(w.lower() == DUMMY for rnd in tr for games in rnd for w in check.said(games))
        if r["n"] != 2 or len(tr) >= r["rounds"]:
            continue
        objs = [o for o in range(len(tr[0])) if len({w for rnd in tr[-3:] for w in check.said(rnd[o])}) > 1]
        if objs:
            assert len(tr) > 5                        # so round 0, the first answers, is never masked
            affected[r["iid"]] = objs
print(f"masked: {sum(map(len, affected.values()))} objects in {len(affected)} pair islands")


def run():
    check.tally.clear()
    del check.mismatches[:]
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        check.main()
    return out.getvalue().splitlines()


as_run = run()
read = check.gzjson
way = None


def masked(path):
    d = read(path)
    iid = os.path.basename(path).split(".")[0]
    if iid in affected and os.path.basename(os.path.dirname(path)) == "traces":
        for o in affected[iid]:
            last = set(check.said(d[-1][o]))
            assert len(last) == 1                     # the last round was in full agreement
            w = DUMMY if way == "for no word" else last.pop()
            for rnd in d[-5:]:
                rnd[o] = [[a, b, w, w] for a, b, _, _ in rnd[o]]
    return d


share = check.Grid.share
check.gzjson = masked
check.Grid.share = lambda self, o, w: 1 if w == DUMMY else share(self, o, w)
for way in ("by the word they stopped on", "for no word"):
    lines = run()
    print(f"\n== counted {way}: check.py gives {len(as_run)} lines as run, {len(lines)} so counted; the lines that "
          "differ:")
    for line in difflib.unified_diff(as_run, lines, "as run", "so counted", n=0, lineterm=""):
        print(line)
