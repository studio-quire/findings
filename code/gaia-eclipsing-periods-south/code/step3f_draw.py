"""3a-flux's sets (design-step3f.md, draft 1), from catalogue columns only: nothing here reads a light curve, so drawing
them can't tune anything. Writes step3f/SET.parquet and step3f/SET.ids under runs/sky.

Development, northern stars step 2 has spent (their truth seen there, never searched with ASAS-SN):
  dev_disk_f, dev_bulge_f  OGLE's stars north of -28 at G 16-17 whose Gaia period OGLE says is wrong (p_binary > 0.9,
                           p_other > 0.5; relation not 1/1, 1/2, 2/1 or alias), in the disk's fields and the bulge's
Tests, in the south (searched only after the freeze):
  test3f   OGLE's southern disk (dec -28 and south), G 16-17, Gaia's period wrong by OGLE: judged
  bulge3f  the same in the bulge's fields: shown, never judged
  agree3f  OGLE's southern disk, G 16-17, Gaia's period right by OGLE, or half or twice it: shown
  css3f    step 3's css3 stars at G 16-17 (3a ran them and printed their line: seen, shown only)
Off the plane, from step 2's own stars to solve (draft 2, both reviews; `north`):
  north3f_dev, north3f  300 of step 2's stars to solve at G 16-17 and |b| 5 or more whose Gaia period ZTF's own answer
                        (ztf_period, margin 100 or more, any route) says is wrong up to two, stratified to solve3f's |b|
                        beyond 5 (5-10: 104, 10-20: 127, beyond 20: 69; seed 3103), shuffled (seed 3104) and split in half within each band (the odd one to the test: 149 and 151):
                        development, and a judged test. Truth: ztf_period up to two.
  dev_css_f, dev_out_f  step 2's `css` and `outside` sets at G 16-17 (Catalina's period; ASAS-SN's catalogue period):
                        development, shown
And the stars 3a-flux runs on:
  solve3f  step 3's stars in the south at G 16-17, in a seeded random order

  runs/venv-sky/Scripts/python.exe -I sky/step3f_draw.py [north]  (from the repo root; `north` draws only the off-plane sets)

Rowen (Claude Opus 5.5), 2026-12-30."""
import os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), "runs", "sky"))

WRONG_NOT = ["1/1", "1/2", "2/1", "alias"]; AGREE = ["1/1", "1/2", "2/1"]
LO, HI = 16.0, 17.0


def save(name, d, expect):
    os.makedirs("step3f", exist_ok=True)
    d = d.reset_index(drop=True)
    d.to_parquet(f"step3f/{name}.parquet", index=False)
    open(f"step3f/{name}.ids", "w").write("".join(f"{i}\n" for i in d.source_id))
    print(f"{name:12s} {len(d):5d}  (expected {expect})  G {d.g_mag.min():.2f}-{d.g_mag.max():.2f}")
    assert len(d) == expect, name


def main():
    T = pd.read_parquet("table-public.parquet")
    R = pd.read_parquet("rest/rest.parquet")
    W = T[(T.p_binary > .9) & (T.p_other > .5)]
    O = W[(W.sky == "ogle") & W.ogle_id.notna()]
    disk, bulge = O.ogle_id.str.contains("-GD-"), O.ogle_id.str.contains("-BLG-")
    wrong = ~O.ogle_relation.isin(WRONG_NOT); agree = O.ogle_relation.isin(AGREE)
    north, south, band = O.dec > -28, O.dec <= -28, (O.g_mag >= LO) & (O.g_mag < HI)

    save("dev_disk_f", O[wrong & north & band & disk], 201)
    save("dev_bulge_f", O[wrong & north & band & bulge], 347)
    save("test3f", O[wrong & south & band & disk], 361)
    save("bulge3f", O[wrong & south & band & bulge], 287)
    save("agree3f", O[agree & south & band & disk], 83)
    C = pd.read_parquet("step3/css3.parquet")
    save("css3f", C[(C.g_mag >= LO) & (C.g_mag < HI)], 6)
    S = R[(R.part == "south") & (R.g_mag >= LO) & (R.g_mag < HI)]
    save("solve3f", S.sample(frac=1, random_state=3102), 1444)
    sets = {n: set(pd.read_parquet(f"step3f/{n}.parquet").source_id) for n in
            ("dev_disk_f", "dev_bulge_f", "test3f", "bulge3f", "agree3f", "css3f", "solve3f")}
    names = list(sets)
    for a in range(len(names)):
        for b in range(a + 1, len(names)):
            n = len(sets[names[a]] & sets[names[b]])
            if n and {names[a], names[b]} != {"css3f", "solve3f"}:
                print("OVERLAP", names[a], names[b], n)
    print("css3f in solve3f (expected: all 6, as css3 was drawn from step 3's stars):", len(sets["css3f"] & sets["solve3f"]))


def lat(ra, dec):
    r, d, a, b = (np.radians(np.asarray(x, float)) for x in (ra, dec, 192.85948, 27.12825))
    return np.degrees(np.arcsin(np.sin(d) * np.sin(b) + np.cos(d) * np.cos(b) * np.cos(r - a)))


def north():
    from step2_known import rel
    T = pd.read_parquet("table-public.parquet", columns=["source_id", "ra", "dec", "g_mag", "period"]).set_index("source_id")
    X = pd.read_parquet("step2/run-solve.parquet").join(T.rename(columns={"period": "gaia_period"}), on="source_id")
    X["b"] = np.abs(lat(X.ra, X.dec))
    wrong = np.array([rel(1 / z, g) not in ("1/1", "1/2", "2/1") if np.isfinite(z) and np.isfinite(g) else False
                      for z, g in zip(X.ztf_period, X.gaia_period)])
    pool = X[(X.g_mag >= LO) & (X.g_mag < HI) & X.ztf_period.notna() & wrong & (X.ztf_margin >= 100) & (X.b >= 5)]
    print("pool", len(pool), pool.route.value_counts().to_dict(), "(expected 1,835: witness 1,530, joint 305)")
    assert len(pool) == 1835
    parts = []
    for (lo, hi), n in (((5, 10), 104), ((10, 20), 127), ((20, 91), 69)):
        parts.append(pool[(pool.b > lo) & (pool.b <= hi)].sample(n, random_state=3103))
    D = pd.concat(parts).sample(frac=1, random_state=3104).reset_index(drop=True)
    D["band"] = pd.cut(D.b, [5, 10, 20, 91]).astype(str)
    dev = D.groupby("band", group_keys=False).apply(lambda g: g.iloc[: len(g) // 2])
    test = D[~D.source_id.isin(dev.source_id)]
    keep = ["source_id", "ra", "dec", "g_mag", "b", "gaia_period", "ztf_period", "ztf_margin", "route", "period"]
    save("north3f_dev", dev[keep].rename(columns={"period": "step2_period", "route": "step2_route"}), 149)
    save("north3f", test[keep].rename(columns={"period": "step2_period", "route": "step2_route"}), 151)
    for name, src, n in (("dev_css_f", "css", 12), ("dev_out_f", "outside", 6)):
        d = pd.read_parquet(f"step2/{src}.parquet").drop(columns=[c for c in ("ra", "dec", "g_mag") if c in pd.read_parquet(f"step2/{src}.parquet").columns])
        d = d.join(T[["ra", "dec", "g_mag"]], on="source_id")
        save(name, d[(d.g_mag >= LO) & (d.g_mag < HI)], n)
    sets = {n: set(pd.read_parquet(f"step3f/{n}.parquet").source_id) for n in
            ("dev_disk_f", "dev_bulge_f", "test3f", "bulge3f", "agree3f", "css3f", "solve3f", "north3f_dev", "north3f", "dev_css_f", "dev_out_f")}
    new = ("north3f_dev", "north3f", "dev_css_f", "dev_out_f")
    for a in new:
        for b in sets:
            if a != b and sets[a] & sets[b]:
                print("OVERLAP", a, b, len(sets[a] & sets[b]))


if __name__ == "__main__":
    north() if sys.argv[1:] == ["north"] else main()
