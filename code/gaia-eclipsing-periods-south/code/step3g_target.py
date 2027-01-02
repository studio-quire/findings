"""Part 5's target (design-step3g.md > What it makes): the rest's stars (rest/rest.parquet, rest_gaia.py) that neither 3a nor
3a-flux gave a period (step3/public-v2.parquet's rows with one), from catalogue files only: no answer of the column is read.
Writes runs/sky/step3g/target.parquet (source_id, part, ra, dec, g_mag, p_other from step 1's public table) and target.ids,
and checks the counts against the design's (11,409: 8,377 south, 2,891 faint north, 92 no position, 49 others).
Not frozen and not part of the method or its tests: for the lookups of who had the periods (step3_others.py get target
--dir step3g) and for the table.
  runs/venv-sky/Scripts/python.exe -I sky/step3g_target.py
Rowen (Claude Opus 5.5), 2026-12-31."""
import os
import pandas as pd

SKY = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "runs", "sky")


def target():
    R = pd.read_parquet(os.path.join(SKY, "rest", "rest.parquet"), columns=["source_id", "part"])
    P2 = pd.read_parquet(os.path.join(SKY, "step3", "public-v2.parquet"), columns=["source_id", "period"])
    T = R[~R.source_id.isin(set(P2.source_id[P2.period.notna()]))]
    pos = pd.read_parquet(os.path.join(SKY, "table-public.parquet"), columns=["source_id", "ra", "dec", "g_mag", "p_other"])
    return T.merge(pos, on="source_id", how="left").reset_index(drop=True)


def main():
    T = target()
    parts = T.part.where(T.part.isin(["south", "faint north", "no position"]), "others").value_counts().to_dict()
    print(len(T), "stars:", parts, "| without ra in table-public:", int(T.ra.isna().sum()))
    assert len(T) == 11409 and parts == {"south": 8377, "faint north": 2891, "no position": 92, "others": 49}, "not the design's counts"
    assert T.source_id.is_unique
    out = os.path.join(SKY, "step3g", "target")
    T.to_parquet(out + ".parquet", index=False)
    open(out + ".ids", "w").write("".join(f"{i}\n" for i in T.source_id))
    print("wrote", out + ".parquet", "and .ids")


if __name__ == "__main__":
    main()
