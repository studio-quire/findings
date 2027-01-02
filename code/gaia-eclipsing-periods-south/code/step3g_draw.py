"""Part 5's pools (Gaia alone, tested off the plane; its design is to come, `sky/design-step3g.md`), from catalogue columns
only: nothing here reads a light curve or a search's answer, so drawing them can't tune anything. Every star is chosen
as the rest were (the first table's p_binary > 0.9 and p_other > 0.5) and has OGLE's period, whatever OGLE says of
Gaia's: which of them are judged, and how, is the design's to say. Writes runs/sky/step3g/POOL.parquet and .ids.

  pool_disk    OGLE's southern disk (the GD lists, dec -28 and south), G 17 and fainter: test3 (under 16) and test3f
               (16-17) took the brighter ones. Unseen by any search but step 1's.
  pool_clouds  the Clouds (`sky` == 'clouds'), all G: off the plane, never searched.
  pool_edge    the rest's own stars that OGLE's lists hold (420; at the edges of OGLE's fields, outside the polygons
               step 1 called OGLE's sky): in the Gaia-alone column now being computed, not yet read.
  fetch_order  pool_disk and pool_clouds interleaved in one seeded random order (seed 3201), so any part already
               fetched is a fair sample of both.

  runs/venv-sky/Scripts/python.exe -I sky/step3g_draw.py      (from the repo root)

Rowen (Claude Opus 5.5), 2026-12-30."""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
OUT = "step3g"
AGREE = ["1/1", "1/2", "2/1"]


def save(name, d, expect):
    os.makedirs(OUT, exist_ok=True)
    d = d.reset_index(drop=True)
    d.to_parquet(f"{OUT}/{name}.parquet", index=False)
    open(f"{OUT}/{name}.ids", "w").write("".join(f"{i}\n" for i in d.source_id))
    print(f"{name:12s} {len(d):5d}  (expected {expect})  G {d.g_mag.min():.2f}-{d.g_mag.max():.2f}  "
          f"Gaia's period within two of OGLE's: {d.ogle_relation.isin(AGREE).sum()}")
    assert len(d) == expect, name


def main():
    cols = ["source_id", "ra", "dec", "g_mag", "p_binary", "p_other", "sky", "period", "ogle_id", "ogle_period", "ogle_relation"]
    T = pd.read_parquet("table-public.parquet", columns=cols)
    W = T[(T.p_binary > .9) & (T.p_other > .5) & T.ogle_id.notna()]
    disk = W[(W.sky == "ogle") & W.ogle_id.str.contains("-GD-") & (W.dec <= -28) & (W.g_mag >= 17)]
    clouds = W[W.sky == "clouds"]
    R = pd.read_parquet("rest/rest.parquet", columns=["source_id", "part"])
    edge = R.merge(W.drop(columns=["sky"]), on="source_id")
    save("pool_disk", disk, 1646)
    save("pool_clouds", clouds, 1387)
    save("pool_edge", edge, 420)
    for a, b in (("disk", "clouds"), ("disk", "edge"), ("clouds", "edge")):
        n = len(set({"disk": disk, "clouds": clouds, "edge": edge}[a].source_id) & set({"disk": disk, "clouds": clouds, "edge": edge}[b].source_id))
        assert n == 0, (a, b, n)
    seen = set()
    for f in ("step3/test3.ids", "step3f/test3f.ids", "step3/bulge3.ids", "step3f/bulge3f.ids", "step3/agree3.ids", "step3f/agree3f.ids"):
        if os.path.exists(f):
            seen |= {int(l) for l in open(f) if l.strip()}
    print("pool stars in 3a's or 3a-flux's OGLE sets (expected 0):", len(seen & (set(disk.source_id) | set(clouds.source_id))))
    both = pd.concat([disk.source_id, clouds.source_id]).to_numpy()
    order = both[np.random.default_rng(3201).permutation(len(both))]
    open(f"{OUT}/fetch_order.ids", "w").write("".join(f"{i}\n" for i in order))
    print("fetch_order", len(order))


if __name__ == "__main__":
    main()
