"""How well OGLE could see in each of its fields, from its public light curves; and DR3's table of eclipsing binaries with
positions, for reproducing the OGLE paper's counts. Resumable. Run from runs/sky as a share job.
1. ogle_fields/epochs.csv: for up to four listed stars a field (one bright, two middling, one faint, drawn with a fixed seed), the
   number of I-band readings, their span, the median stated error and the star's magnitude. A field's readings are the same for
   all its stars to within a chip; the errors against magnitude give OGLE's noise.
2. eb_dr3/NNN.parquet: source_id, position at 2016.0, proper motion, G, frequency and ranking of DR3's 2,184,477 entries.
Rowen (Claude Opus 5.5), 2026-12-20."""
import io, os, sys, time
import numpy as np, pandas as pd
from flag_data import OGLE, call, patient
from more_data import run

def curves():
    I = pd.read_parquet('ogle_fields/listed.parquet'); I = I[I.field != '']; R = []
    for r in ('ogle26/blg-', 'ogle26/gd-', 'ogle_other/lmc-ecl-', 'ogle_other/smc-ecl-'):
        for f in ('ecl.dat', 'ell.dat'): R.append(pd.read_csv(r + f, sep=r'\s+', header=None, usecols=[0, 1, 3], names=['id', 'imag', 'v', 'per', 't0', 'd1', 'd2'], na_values='-'))
    I = I.merge(pd.concat(R), on='id'); rng = np.random.default_rng(4); I['u'] = rng.random(len(I)); I['bin'] = pd.cut(I.imag, [0, 15.5, 17, 18, 30], labels=False); pick = I.sort_values('u').drop_duplicates(['field', 'bin'])
    out = 'ogle_fields/epochs.csv'; have = set(pd.read_csv(out).id) if os.path.exists(out) else set(); todo = pick[~pick.id.isin(have)].sort_values(['u']); print(len(pick), 'curves to read,', len(have), 'read before', flush=True); t = time.time(); buf = []
    for k, r in enumerate(todo.itertuples()):
        reg = r.id.split('-')[1].lower(); b = patient(lambda: call(f"{OGLE}{reg}/ecl/{'phot_ogle4' if reg in ('blg', 'gd') else 'phot'}/I/{r.id}.dat", timeout=60).read(), r.id, tries=4); a = np.loadtxt(io.BytesIO(b), ndmin=2) if b.strip() else np.zeros((0, 3)); n = len(a)
        buf.append((r.id, r.field, r.chip, r.imag, r.per, n, a[0, 0] if n else 0, a[-1, 0] if n else 0, np.median(a[:, 2]) if n else np.nan, np.median(a[:, 1]) if n else np.nan)); time.sleep(0.25)
        if len(buf) == 50 or k == len(todo) - 1: pd.DataFrame(buf, columns='id field chip imag per n first last err med'.split()).to_csv(out, mode='a', header=not os.path.exists(out), index=False); buf = []
        if k % 1000 == 0: print(time.strftime('%H:%M'), k, 'curves', round(time.time() - t), 's', flush=True)

def dr3(step=40000):
    os.makedirs('eb_dr3', exist_ok=True); q = 'SELECT e.source_id, g.ra, g.dec, g.pmra, g.pmdec, g.phot_g_mean_mag, e.frequency, e.global_ranking, e.model_type FROM gaiadr3.vari_eclipsing_binary AS e JOIN gaiadr3.gaia_source AS g ON g.source_id = e.source_id WHERE e.source_id >= {} AND e.source_id < {}'
    # the ids aren't known beforehand: cut the sky at DR4's own quantiles, finely enough that no piece reaches the archive's cap of 50000 rows
    ids = np.sort(pd.read_parquet('eb_core.parquet', columns=['source_id']).source_id.to_numpy()); cut = [0, *ids[25000::25000].tolist(), 2 ** 63 - 1]; total = 0
    for k, (a, b) in enumerate(zip(cut[:-1], cut[1:])):
        path = f'eb_dr3/{k:03d}.parquet'
        if not os.path.exists(path):
            def go():
                d = pd.read_csv(io.BytesIO(run(q.format(a, b)))); assert len(d) < 49999, len(d); assert d.source_id.is_unique; d.to_parquet(path + '.tmp', index=False); os.replace(path + '.tmp', path)
            patient(go, path); time.sleep(3)
        total += len(pd.read_parquet(path, columns=['source_id']))
        if k % 10 == 0: print(time.strftime('%H:%M'), path, total, 'rows so far', flush=True)
    print(total, 'rows (DR3 says 2184477)', flush=True); assert total == 2184477, total

if __name__ == '__main__': {'curves': curves, 'dr3': dr3}[sys.argv[1]]()
