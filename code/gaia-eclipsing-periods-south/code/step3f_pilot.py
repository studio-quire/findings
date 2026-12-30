"""3a-flux's pilot (before its design): amounts and noise of ASAS-SN V3 curves at G 16-17.5, read in flux, on spent
northern development stars (OGLE's disk north of -28 whose Gaia period OGLE says is wrong; their truth seen in step 2,
never searched with ASAS-SN). No period is searched and no curve is folded: visits, per-visit signal to noise at the
star's level, how many visits a linear-flux reader keeps under newp.group's 0.4 error cut, blending.

  runs/venv-sky/Scripts/python.exe -I sky/step3f_pilot.py draw      -> runs/sky/step3f/pilot.ids (30 at G 16-17, 10 at 17-17.5; seed 3101)
  (fetch: sky/asassn_v3.py runs/sky/step3f/pilot.ids runs/sky/asassn/v3 --crowding)
  runs/venv-sky/Scripts/python.exe -I sky/step3f_pilot.py read      -> runs/sky/step3f/pilot-summary.csv, printed by band

Rowen (Claude Opus 5.5), 2026-12-30."""
import json, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
from asassn_read import visits, header

MAX_ERR, MIN_GROUP = 0.4, 20


def dev_pool():
    T = pd.read_parquet("table-public.parquet")
    W = T[(T.p_binary > .9) & (T.p_other > .5)]
    O = W[(W.sky == "ogle") & W.ogle_id.notna()]
    wrong = ~O.ogle_relation.isin(["1/1", "1/2", "2/1", "alias"])
    return O[wrong & (O.dec > -28) & O.ogle_id.str.contains("-GD-")]


def draw():
    O = dev_pool()
    a = O[(O.g_mag >= 16) & (O.g_mag < 17)].sample(30, random_state=3101)
    b = O[(O.g_mag >= 17) & (O.g_mag < 17.5)].sample(10, random_state=3101)
    P = pd.concat([a, b]); open("step3f/pilot.ids", "w").write("".join(f"{i}\n" for i in P.source_id))
    print(len(P), "drawn: G", P.g_mag.round(2).tolist())


def crowd(sid):
    p = f"asassn/v3/{sid}.json"
    if not os.path.exists(p):
        return np.nan
    j = json.load(open(p, encoding="utf-8")); c = j.get("crowding") or {}
    ap = [x for x in c.get("apertures", []) if x.get("radius_pix") == j.get("default_aperture")] or c.get("apertures", [])
    return float(ap[0]["percent"]) if ap and ap[0].get("percent") is not None else np.nan


def read(ids_file="step3f/pilot.ids", out="step3f/pilot-summary.csv"):
    ids = [int(l) for l in open(ids_file) if l.strip()]
    G = pd.concat([dev_pool().set_index("source_id").g_mag, pd.read_parquet("rest/rest.parquet").set_index("source_id").g_mag])
    G = G[~G.index.duplicated()]
    um = {int(l.split()[0]) for l in open("asassn/v3/unmatched.txt")} if os.path.exists("asassn/v3/unmatched.txt") else set()
    rows = []
    for i in ids:
        o = dict(source_id=i, G=G.get(i), matched=i not in um)
        f = f"asassn/v3/{i}.csv"
        if not os.path.exists(f):
            rows.append(o); continue
        d = pd.read_csv(f, comment="#"); obj = header(f); v = visits(d)
        o.update(rows=len(d), q0=int((d.quality == 0).sum()), visits=len(v), cat_g=obj.get("mag"), crowd=crowd(i),
                 release=next((l.split("release ")[1][:16] for l in open(f, encoding="utf-8") if "release " in l), None))
        kept, sn, groups, vg = 0, [], 0, 0
        for (cam, band), g in v.groupby(["camera", "band"], sort=True):
            med = np.median(g.f)
            if med <= 0:
                continue
            err = 1.0857 * g.e / med
            if band == "g":
                vg += len(g); sn.append(med / np.median(g.e))
            if int((err < MAX_ERR).sum()) >= MIN_GROUP:
                kept += int((err < MAX_ERR).sum()); groups += 1
        gq = d[(d.quality == 0) & (d.band == "g") & (d.flux > 0)]
        med_g = float(np.median(-2.5 * np.log10(gq.flux) + 16.4)) if len(gq) else np.nan
        old = v[v.f / v.e >= 2.0]                                  # 3a's reader: visits under 2 sigma dropped
        o.update(g_visits=vg, sn_g=round(float(np.median(sn)), 2) if sn else np.nan, kept_flux=kept, groups=groups,
                 kept_3a=int(((1.0857 * old.e / old.f) < MAX_ERR).sum()), med_g=round(med_g, 2),
                 excess=round(obj.get("mag") - med_g, 2) if obj.get("mag") is not None and np.isfinite(med_g) else np.nan)
        rows.append(o)
    S = pd.DataFrame(rows); S.to_csv(out, index=False)
    S["band"] = pd.cut(S.G, [16, 16.5, 17, 17.5], right=False)
    print(S.groupby("band", observed=True).agg(n=("G", "size"), matched=("matched", "mean"), visits=("visits", "median"),
          sn_g=("sn_g", "median"), kept_flux=("kept_flux", "median"), kept_3a=("kept_3a", "median"),
          crowd=("crowd", "median"), excess=("excess", "median")).round(2).to_string())
    print(S.drop(columns="band").sort_values("G").to_string(index=False))




def draw_target():
    """30 of the stars 3a-flux would solve (south, G 16-17), the first in rest.ids's seeded order past the Gaia pilot's
    600: amounts only, as the 12-28 pilots were."""
    R = pd.read_parquet("rest/rest.parquet").set_index("source_id")
    order = [int(l) for l in open("rest/rest.ids") if l.strip()][600:]
    pick = [i for i in order if R.loc[i, "part"] == "south" and 16 <= R.loc[i, "g_mag"] < 17][:30]
    open("step3f/pilot-target.ids", "w").write("".join(f"{i}\n" for i in pick)); print(len(pick), "drawn")


if __name__ == "__main__":
    {"draw": draw, "read": read, "draw_target": draw_target, "read_target": lambda: read("step3f/pilot-target.ids", "step3f/pilot-target-summary.csv")}[sys.argv[1]]()
