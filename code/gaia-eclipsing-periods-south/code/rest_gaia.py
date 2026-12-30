"""Gaia's readings for the candidates step 2 couldn't reach, for whatever the sky line does with them next (the south above all): stars with p_binary > 0.9 and p_other > 0.5
in the first table, outside OGLE's fields and the Clouds (`sky` == 'else'), and not among step 2's 27,906 (so south of -28, or brighter than G 12.5, or fainter than 19.5).
In a seeded random order, so whatever part is already fetched is a fair sample for a pilot. ESA's archive gets one request at a time from us, so this first waits for the job
named on the command line (step2-gaia-all) to end, however it ends. Resumable (lightcurves.py's done.txt); the stars a batch lost are asked for once more at the end.
Run from runs/sky as a net share job:
  python ../../sky/rest_gaia.py [WAIT_FOR_JOB_ID] [--dry]      -> rest/rest.ids, lc/rest/part-*.csv
Rowen (Claude Opus 5.5), 2026-12-28."""
import glob, os, subprocess, sys, time
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
IDS, OUT = 'rest/rest.ids', 'lc/rest'


def fetch(ids, out, batch): subprocess.check_call([sys.executable, '-u', os.path.join(HERE, 'lightcurves.py'), ids, out, '--batch', str(batch), '--pause', '1'])


def again(ids, out):
    """As step2_gaia.py: stars whose batch came back without them are asked for again, five at a time, once; again.txt names them."""
    if os.path.exists(out + '/again.txt'): return
    have = set().union(*(set(pd.read_csv(f, usecols=['source_id'], dtype=str).source_id) for f in glob.glob(out + '/part-*.csv'))); done = open(out + '/done.txt').read().split()
    gone = [i for i in done if i not in have]; print(len(gone), 'came back without readings', flush=True)
    if gone: open(out + '/done.tmp', 'w').write('\n'.join(i for i in done if i in have) + '\n'); os.replace(out + '/done.tmp', out + '/done.txt'); fetch(ids, out, 5)
    open(out + '/again.txt', 'w').write('\n'.join(gone))


def part(c):
    """92 stars have no position in the table (no gaia_source row), and 6 have g_mag 19.5 exactly as the deposit rounds it, on step 2's faint edge (12-28; the
    first version called all 98 'faint north' or 'bright north')."""
    north = c.dec >= -28
    return np.select([c.dec.isna(), c.dec < -28, north & (c.g_mag < 12.5), north & (c.g_mag > 19.5)],
                     ['no position', 'south', 'bright north', 'faint north'], 'north, in reach')


def build():
    t = pd.read_parquet('deposit/gaia-dr4-eclipsing-odds.parquet', columns=['source_id', 'dec', 'g_mag', 'p_binary', 'p_other', 'sky'])
    s2 = set(pd.read_parquet('deposit2/gaia-dr4-eclipsing-periods.parquet', columns=['source_id']).source_id)
    c = t[(t.p_binary > .9) & (t.p_other > .5) & (t.sky == 'else') & ~t.source_id.isin(s2)].copy()
    c['part'] = part(c)
    print(len(c), 'stars:', c.part.value_counts().to_dict(), flush=True)
    ids = c.source_id.to_numpy()[np.random.default_rng(20261228).permutation(len(c))]
    os.makedirs('rest', exist_ok=True); c.to_parquet('rest/rest.parquet', index=False)
    open(IDS + '.tmp', 'w').write('\n'.join(map(str, ids)) + '\n'); os.replace(IDS + '.tmp', IDS)


if __name__ == '__main__':
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    if not os.path.exists(IDS): build()
    if '--dry' in sys.argv: sys.exit()
    if args:                                                    # finished jobs stay in .share/jobs a while with state done, failed or cancelled; then they're archived
        import json
        f = os.path.join(ROOT, '.share/jobs', args[0] + '.json')
        def live():
            try: return json.load(open(f, encoding='utf-8')).get('state') not in ('done', 'failed', 'cancelled')
            except FileNotFoundError: return False
            except ValueError: return True                     # caught mid-write: look again later
        while live():
            print(time.strftime('%m-%d %H:%M'), 'waiting for', args[0], flush=True); time.sleep(600)
    print('==', time.strftime('%m-%d %H:%M'), 'fetching', flush=True); fetch(IDS, OUT, 20); again(IDS, OUT); print('== done', time.strftime('%m-%d %H:%M'), flush=True)
