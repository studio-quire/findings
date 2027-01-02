"""Part 5 after THE TEST failed: the fresh pools for the shape refit's test (design-step3g.md, "The table's odds after the
failure"), from catalogue columns only, as the pools were drawn (step3g_draw.py) but one band lower in p_binary: every
star OGLE lists with p_other over 0.5 and p_binary over 0.8 up to 0.9 (the target and the pools are over 0.9), so none
is a pool star or a star to solve. Nothing here reads a light curve or an answer.

  fresh_disk    OGLE's southern disk as pool_disk (sky 'ogle', the GD lists, dec -28 and south, G 17 and fainter)
  fresh_clouds  the Clouds as pool_clouds (sky 'clouds'), all G
  fresh_bulge   OGLE's bulge south of the pools' reach (sky 'ogle', the BLG lists, dec -28 and south), G 17 and fainter:
                a sky the shape refit wasn't levelled on (no development fitting row lies south of -28, and no pool
                but the edges' 109 answers there); added 12-31 21:3x after Fable's review of the design
  fresh_order   all three in one seeded random order (seed 3306), so any part already fetched is a fair sample of each

Every star is checked against every earlier set of the sky line (the .ids under step3, step3f and step3g, and step 2's
sets), and any found there is dropped and counted. Writes runs/sky/step3g/fresh_*.parquet and .ids.

  runs/venv-sky/Scripts/python.exe -I sky/step3g_fresh_draw.py      (from the repo root)

Rowen (Claude Opus 5.5), 2026-12-31."""
import glob, os
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))
OUT = "step3g"
AGREE = ["1/1", "1/2", "2/1"]
STEP2 = ("agree", "css", "known", "outside", "solve", "sure", "table", "tess", "test")


def earlier():
    seen = set()
    for f in glob.glob("step3/*.ids") + glob.glob("step3f/*.ids") + glob.glob("step3g/*.ids"):
        if os.path.basename(f).startswith("fresh_"):
            continue
        seen |= {int(l) for l in open(f) if l.strip()}
    for s in STEP2:
        seen |= set(pd.read_parquet(f"step2/{s}.parquet", columns=["source_id"]).source_id)
    return seen


def save(name, d):
    d = d.reset_index(drop=True)
    d.to_parquet(f"{OUT}/{name}.parquet", index=False)
    open(f"{OUT}/{name}.ids", "w").write("".join(f"{i}\n" for i in d.source_id))
    print(f"{name:13s} {len(d):5d}  G {d.g_mag.min():.2f}-{d.g_mag.max():.2f}  p_binary {d.p_binary.min():.3f}-{d.p_binary.max():.3f}  "
          f"DR4 within two of OGLE's: {d.ogle_relation.isin(AGREE).sum()}")


def main():
    cols = ["source_id", "ra", "dec", "g_mag", "p_binary", "p_other", "sky", "period", "ogle_id", "ogle_period", "ogle_relation"]
    T = pd.read_parquet("table-public.parquet", columns=cols)
    W = T[(T.p_binary > .8) & (T.p_binary <= .9) & (T.p_other > .5) & T.ogle_id.notna() & (T.ogle_period > 0)]
    disk = W[(W.sky == "ogle") & W.ogle_id.str.contains("-GD-") & (W.dec <= -28) & (W.g_mag >= 17)]
    clouds = W[W.sky == "clouds"]
    bulge = W[(W.sky == "ogle") & W.ogle_id.str.contains("-BLG-") & (W.dec <= -28) & (W.g_mag >= 17)]
    seen = earlier()
    for name, d in (("fresh_disk", disk), ("fresh_clouds", clouds), ("fresh_bulge", bulge)):
        hit = d.source_id.isin(seen)
        print(f"{name}: {len(d)} drawn, {int(hit.sum())} in an earlier set, dropped")
        save(name, d[~hit])
    F = [pd.read_parquet(f"{OUT}/fresh_{k}.parquet").source_id for k in ("disk", "clouds", "bulge")]
    assert sum(map(len, F)) == len(set().union(*map(set, F))), "a star in two fresh skies"
    both = pd.concat(F).to_numpy()
    order = both[np.random.default_rng(3306).permutation(len(both))]
    open(f"{OUT}/fresh_order.ids", "w").write("".join(f"{i}\n" for i in order))
    print("fresh_order", len(order))


if __name__ == "__main__":
    main()
