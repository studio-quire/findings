# Audit of the r = 4 classification outputs: one file per representative, headers, counters, endings.
import os, re, sys, collections
root = "runs/check5"
tot = collections.Counter()
for c in range(3):
    reps = [tuple(map(int, l.split())) for l in open(f"{root}/reps_r4_c0{c}.txt") if l.strip()]
    assert len(set(reps)) == len(reps)
    d = f"{root}/c4c0{c}"
    names = sorted(os.listdir(d))
    want = [f"l_r4_c0{c}_{i:06d}.txt" for i in range(len(reps))]
    extra = set(names) - set(want); missing = set(want) - set(names)
    print(f"class {c}: reps {len(reps)} files {len(names)} extra {sorted(extra)[:5]} missing {sorted(missing)[:5]}")
    stat = collections.Counter(); secs = 0.0; mt = []
    for i, nm in enumerate(want):
        if nm in missing: continue
        p = f"{d}/{nm}"; L = open(p).read().split("\n"); mt.append(os.path.getmtime(p))
        m = re.fullmatch(r"tuple (\d+) (\d+) (\d+) (\d+) processed (\d)", L[0])
        if not m or tuple(map(int, m.groups()[:4])) != reps[i]: print("  HEADER MISMATCH", nm, L[0], reps[i]); stat["hdr"] += 1; continue
        proc = int(m.group(5))
        kv = L[1].split(); f = {}
        j = 0
        while j < len(kv):
            if kv[j] == "nodes": f["nodes"] = list(map(int, kv[j+1:j+5])); j += 5
            else: f[kv[j]] = int(kv[j+1]); j += 2
        if f["tuples"] != 1: print("  tuples != 1", nm)
        if L[-1] != "" or L[-2] != "DONE": print("  NOT DONE", nm); stat["notdone"] += 1
        s8 = [x for x in L if x.startswith("S8 ")]
        apn = [x for x in L if x.startswith("APN ")]
        assert len(apn) == 1
        ma = re.fullmatch(r"APN (\d+) of (\d+)", apn[0]); good, nres = map(int, ma.groups())
        if good != nres or nres != len(s8) or nres != f["found"]: print("  COUNT MISMATCH", nm, apn, len(s8), f["found"]); stat["cnt"] += 1
        for x in s8:
            if not x.startswith("S8 APN rad0 186 rad2 65 rad4 4 rad6 0 :") or len(x.split(":")[1].split()) != 8: print("  odd S8", nm, x[:60]); stat["oddS8"] += 1
        secs += float([x for x in L if x.startswith("seconds")][0].split()[1])
        # state classification
        if f["sets"] == 0:
            key = "inadmissible"
            if proc or f["k4"] or f["skippedK3"] or f["f0"] or f["found"]: print("  odd inadmissible", nm)
        elif f["skippedK3"]:
            key = "skippedK3"; print("  skippedK3 at", nm, L[0])
        elif f["k4"] == 1 and proc == 1 and f["k5"] == 0:
            key = "processed"
            if f["nodes"][0] == 0 and f["f1"] >= 15: stat["proc_no_first_level"] += 1
            if f["f1"] < 15: stat["f1<15"] += 1
            if f["f1"] != f["f1max"] or f["f0"] != f["f0max"]: print("  max mismatch", nm)
            if f["f0"] < f["f1"]: print("  f0<f1", nm)
            hist = L[2].split()
            h = 0; n = f["f1"]
            while n: h += 1; n >>= 1
            if hist != ["hist", f"{h}:1"]: print("  hist odd", nm, hist)
            if f["found"] != (f["nodes"][3] > 0) * f["found"]: print("  found without nodes3", nm)
        else:
            key = "ODD"; print("  ODD state", nm, L[0], L[1])
        stat[key] += 1; stat["S8"] += len(s8); 
        for q in range(4): stat[f"nodes{q}"] += f["nodes"][q]
        stat["f0"] += f["f0"]; stat["f1"] += f["f1"]
    import time
    print("  ", dict(stat), f"hours {secs/3600:.1f}", "mtime", time.strftime("%m-%d %H:%M", time.localtime(min(mt))), "to", time.strftime("%m-%d %H:%M", time.localtime(max(mt))))
