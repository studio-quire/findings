"""How much of each answer's cycle the readings cover (design-step2.md, "What could go wrong": periods near a day or a simple fraction of one, where ZTF's nightly readings see only part
of the cycle, are flagged, and believed only where Gaia's readings fill the gap). For every answered star of step2/table.parquet: the readings the search used (newp.join: ZTF's and
Gaia's), folded at the period found; the longest stretch of the cycle without a ZTF reading, and the same with Gaia's readings (G, BP, RP) added.
  python step2_gaps.py           -> step2/gaps.parquet (source_id, gap_ztf, gap_both, n_ztf_used, n_gaia_used, t_first, t_last), and the spread of both
  python step2_gaps.py SET...    the same for a set's scored run (step2/run-SET.parquet) -> step2/gaps-SET.parquet
  python step2_gaps.py look      the tests' scored stars split by the rule fixed 12-27 23:07 (design-step2.md, "What could go wrong"): right up to two in each part
Run from runs/sky (a share job: it reads every star's readings). Not part of the method or its tests. Rowen (Claude Opus 5.5), 2026-12-27."""
import os, sys, time
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import newp as N
from load import load


def longest_gap(t, P):
    if len(t) < 2: return 1.
    ph = np.sort((t / P) % 1); return float(max(np.max(np.diff(ph)), 1 - ph[-1] + ph[0]))


def gaps(T, G, out):
    rows = []; print(time.strftime('%m-%d %H:%M'), len(T), 'answers; Gaia curves for', len(G), flush=True)
    for k, r in enumerate(T[['source_id', 'period']].itertuples(index=False)):
        f = f'ztf/{r.source_id}.npz'; z = np.load(f)['a'] if os.path.exists(f) else None; z = z if z is not None and len(z) else None
        a = N.join(G.get(r.source_id), z); t = a[:, 0]; zt = a[:, 3] >= 10
        rows.append(dict(source_id=r.source_id, gap_ztf=longest_gap(t[zt], r.period), gap_both=longest_gap(t, r.period), n_ztf_used=int(zt.sum()), n_gaia_used=int((~zt).sum()),
                         t_first=float(t.min()) + 2455197.5, t_last=float(t.max()) + 2455197.5))      # the readings' span as JD (each telescope's own clock: minutes don't matter here)
        if k % 5000 == 4999: print(k + 1, flush=True)
    D = pd.DataFrame(rows); D.to_parquet(out, index=False); return D


def look():
    """The rule: gap_ztf over 0.1 -> believe only where gap_both is under 0.1. Each test's scored stars (raw: nothing excused; and with the other survey's mistakes excused, as the tests counted)."""
    for name, sets in (('test', ['test']), ('outside-tess-css', ['outside', 'tess', 'css']), ('agree', ['agree'])):
        S = pd.read_parquet(f'step2/scored-{name}.parquet'); Gp = pd.concat([pd.read_parquet(f'step2/gaps-{s}.parquet') for s in sets]); S = S.merge(Gp, on='source_id', how='left')
        part = np.select([S.gap_ztf <= .1, S.gap_both < .1], ['ZTF covers the cycle', 'ZTF gap over 0.1, Gaia fills it'], 'ZTF gap over 0.1, Gaia leaves one too')
        few = S.nz < 60
        print(f'\n{name}: {len(S)} scored stars')
        for (p_, r_), v in S.groupby([part, S.route]):
            c = v[~v.theirs]; print(f'  {p_:40s} {r_:8s} n {len(v):5d}  right up to two: raw {v.two.mean():.3f}, excused {c.two.mean():.3f} (n {len(c)})  said {v.p_two.mean():.3f}  of them fewer than 60 ZTF readings: {int(few[v.index].sum())}')


if __name__ == '__main__':
    if sys.argv[1:] == ['look']: look(); sys.exit()
    if len(sys.argv) > 1:
        for name in sys.argv[1:]:
            T = pd.read_parquet(f'step2/run-{name}.parquet'); T = T[T.route.isin(['witness', 'joint'])]; G = load('lc/step2' if name == 'known' else f'lc/step2-{name}')
            D = gaps(T, G, f'step2/gaps-{name}.parquet'); print(name, 'ZTF gap over 0.1:', int((D.gap_ztf > .1).sum()), 'of', len(D), '; Gaia fills it in', int(((D.gap_ztf > .1) & (D.gap_both < .1)).sum()))
        sys.exit()
    T = pd.read_parquet('step2/table.parquet'); T = T[T.answer.isin(['witness', 'joint'])]; G = {}
    for s in T.found_in.unique(): G.update(load(f'lc/step2-{s}'))
    D = gaps(T, G, 'step2/gaps.parquet')
    q = lambda v: np.round(np.quantile(v, [.5, .9, .99]), 3).tolist()
    print(time.strftime('%m-%d %H:%M'), 'done. longest gap in the cycle, quantiles .5 .9 .99: ZTF alone', q(D.gap_ztf), '| with Gaia', q(D.gap_both))
    for c in (.05, .1, .2, .3): print(f'  ZTF leaves a gap over {c}: {int((D.gap_ztf > c).sum())}; of those, Gaia leaves one over {c} too: {int(((D.gap_ztf > c) & (D.gap_both > c)).sum())}')
