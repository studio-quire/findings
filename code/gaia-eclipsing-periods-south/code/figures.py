"""The page's figures. Run from runs/sky: `python figures.py gallery|tests|aliases OUT.png`. Rowen (Claude Opus 5.5), 2026-12-21."""
import sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, pandas as pd, pyarrow.dataset as ds
INK, SOFT, GRID, S1, S2, S3 = '#191919', '#666666', '#e6e6e6', '#257de0', '#f47230', '#00b894'
plt.rcParams.update({'font.family': 'Segoe UI', 'font.size': 11, 'axes.edgecolor': GRID, 'axes.labelcolor': SOFT, 'xtick.color': SOFT, 'ytick.color': SOFT, 'text.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'figure.facecolor': 'white', 'axes.facecolor': 'white'})

def gallery(out):
    """Twelve stars new in DR4 that OGLE's collection leaves out although its data should show them, folded from ZTF's readings, with Gaia's curve."""
    import ztf_judge as J
    R = pd.concat([pd.read_parquet(f'ztf_{s}.parquet') for s in ('new', 'shallow')]); L = pd.read_parquet('labels.parquet', columns=['source_id', 'P', 'S', 'listed', 'phot_g_mean_mag']); R = R.drop(columns=['S', 'listed', 'P'], errors='ignore').merge(L, on='source_id'); R = R[~R.listed & R.outcome.isin(['right', 'half']) & (R.see >= .95) & (R.S > 60)]; broad = R.sample_classification.isin(['0GE', '1GE', '2G-B', '2G-C', '2GE-B'])
    pick = pd.concat([R[~broad & (R.P < 20)].sort_values('rho', ascending=False).head(24).sample(8, random_state=4).sort_values('P'), R[broad & (R.P < 1)].sort_values('rho', ascending=False).head(24).sample(4, random_state=4).sort_values('P')]); T = ds.dataset('eb/data', format='parquet').to_table(filter=ds.field('source_id').isin(pick.source_id.tolist())).to_pandas().set_index('source_id')
    f, ax = plt.subplots(3, 4, figsize=(13, 7.6))
    for a, r in zip(ax.flat, pick.itertuples()):
        m = T.loc[r.source_id]; s = J.Star(np.load(f'ztf/{r.source_id}.npz')['a'], m); ph = (s.x * m.frequency + r.shift) % 1; t = J.template(m); g = np.arange(len(t)) / len(t); lo = g[np.argmax(t)]; ph, base = (ph - lo + .25) % 1, np.average(t[(((s.x * m.frequency + r.shift) % 1) * len(t)).astype(int) % len(t)], weights=s.w); n = 50; b = (ph * n).astype(int); md = np.array([np.median(s.Y[b == i]) if (b == i).sum() > 4 else np.nan for i in range(n)]); x = np.linspace(0, 1, 800, endpoint=False); y = t[(((x + lo - .25) % 1) * len(t)).astype(int)] - base; top = max(np.nanmax(md), y.max()); bot = min(np.nanmin(md), y.min()); h = top - bot
        a.plot(ph, s.Y, 'o', ms=1.6, mew=0, color='#c9d3de', zorder=1); a.plot(x, y, color=S2, lw=2, zorder=2); a.plot((np.arange(n) + .5) / n, md, 'o', ms=4.5, mew=.8, mec='white', color=S1, zorder=3); a.set_ylim(top + .18 * h, bot - .3 * h); a.set_xlim(0, 1); a.set_xticks([]); a.spines['bottom'].set_visible(False); a.locator_params(axis='y', nbins=4); a.set_title(f'{r.P:.3f} days, G {r.phot_g_mean_mag:.1f}', fontsize=11, loc='left', color=INK)
    f.supylabel('brightness change, magnitudes (fainter is down)', fontsize=11, color=SOFT); h = [plt.Line2D([], [], marker='o', ls='', color=S1, ms=6), plt.Line2D([], [], color=S2, lw=2), plt.Line2D([], [], marker='o', ls='', color='#c9d3de', ms=4)]; f.legend(h, ['ZTF, medians along one cycle', "Gaia's published curve, not fitted to ZTF", 'single ZTF readings'], loc='upper left', bbox_to_anchor=(.035, .995), ncol=3, frameon=False, fontsize=11); f.tight_layout(rect=(.01, 0, 1, .95)); f.savefig(out, dpi=110); print(pick.source_id.tolist())

def bins(log, head):
    """The table 'predicted against found' of one quantity in a test's log: bin, n, cells, predicted, found, diff, err."""
    t = open(f'../../sky/logs/{log}', encoding='utf8').read().split('\n===== '); t = [b for b in t if b.startswith(head)][0].splitlines(); i = next(k for k, l in enumerate(t) if l.startswith('bin')); R = []
    for l in t[i + 1:]:
        if not l.startswith('['): break
        R.append([float(x) for x in l.split(')', 1)[1].split()[:6]])
    return pd.DataFrame(R, columns='n cells predicted found diff err'.split())

def tests(out):
    """Stated odds against what was found, in the tests: three questions, a dot a bin of stated odds with 15 stars or more, bars of one standard error."""
    import os
    both = lambda head: (lambda a: a.assign(w=a.n).groupby('k').apply(lambda g: pd.Series(dict(n=g.n.sum(), predicted=np.average(g.predicted, weights=g.n), found=np.average(g.found, weights=g.n), err=np.sqrt(np.sum((g.err * g.n) ** 2)) / g.n.sum()))))(pd.concat([bins('test-1-2-3.txt', f'TEST {k}: {head}').assign(k=lambda d: np.digitize(d.predicted, [.02, .05, .1, .2, .3, .4, .5, .6, .7, .8, .9, .95, .98])) for k in ('1, the bulge', '2, the disk')]))
    O, K, C, Z = ('OGLE\'s sky, held out', S1, 'o'), ('Kepler\'s stars', S2, 's'), ('the Magellanic Clouds', S3, 'D'), ('random stars, by ZTF', INK, '^')
    P = [('Is the listed period right?', 'binaries, all', [(O, both('p_right among')), (C, bins('test-1-2-3.txt', 'TEST 3, the Magellanic Clouds: p_right among')), (K, bins('test-4-kepler.txt', 'p_right'))]), ('Is it a binary?', 'stars new in DR4 (Kepler: all)', [(O, both('p_binary, stars new')), (C, bins('test-1-2-3.txt', 'TEST 3, the Magellanic Clouds: p_binary, stars new')), (K, bins('test-4-kepler.txt', 'p_binary'))]), ('A binary, its period right up to a factor of two?', 'all entries', [(K, bins('test-4-kepler.txt', 'good up to'))])]
    if os.path.exists('random-bins.csv'): P[2][2].insert(0, (Z, pd.read_csv('random-bins.csv')))
    f, ax = plt.subplots(1, 3, figsize=(13, 5.1)); seen = {}
    for a, (t, sub, L), at in zip(ax, P, (62, 62, 28)):
        a.plot([0, 100], [0, 100], ls=(0, (6, 4)), lw=1.5, color=SOFT, zorder=1); a.grid(color=GRID, lw=.8); a.set_axisbelow(True); a.text(at, at - 9, 'as stated', rotation=45, rotation_mode='anchor', transform_rotates_text=True, color=SOFT, fontsize=10)
        for (name, c, m), d in L: d = d[d.n >= 15]; a.errorbar(100 * d.predicted, 100 * d.found, 100 * d.err, fmt='none', ecolor=c, elinewidth=1.3, alpha=.6, zorder=2); seen[name] = a.plot(100 * d.predicted, 100 * d.found, m, ms=9, mfc=c, mec='white', mew=1.4, zorder=3)[0]
        a.set_xlim(-3, 103); a.set_ylim(-3, 103); a.set_aspect('equal'); a.set_xticks(range(0, 101, 25)); a.set_yticks(range(0, 101, 25)); a.xaxis.set_major_formatter('{x:.0f}%'); a.yaxis.set_major_formatter('{x:.0f}%'); a.set_title(t, loc='left', fontsize=12.5, pad=24); a.text(0, 1.025, sub, transform=a.transAxes, color=SOFT, fontsize=10.5); a.set_xlabel('stated')
    ax[0].set_ylabel('found'); f.legend(seen.values(), seen.keys(), loc='upper left', bbox_to_anchor=(.03, 1.0), ncol=4, frameon=False, fontsize=11); f.tight_layout(rect=(0, 0, 1, .94)); f.savefig(out, dpi=110)

def aliases(out):
    """Five of OGLE's daily aliases, drawn at random (seed 1), in Gaia's own G readings: folded at OGLE's period above, at Gaia's below. Every reading twice, over two cycles."""
    from load import load
    A = pd.read_csv('alias_check.csv').sort_values('id').sample(5, random_state=1).sort_values('G'); D = load('lc/alias'); f, ax = plt.subplots(2, 5, figsize=(13, 5.4), sharey='col', sharex=True)
    for c, r in enumerate(A.itertuples()):
        a = D[r.source_id]; a = a[a[:, 3] == 0]; t, y = a[:, 0] - a[np.argmax(a[:, 1]), 0], a[:, 1]; lo, hi = np.percentile(y, [1, 99]); h = hi - lo
        for k, (P, who) in enumerate(((r.P_ogle, 'OGLE'), (r.P_gaia, 'Gaia'))): b = ax[k, c]; ph = (t / P + .25) % 1; b.plot(np.r_[ph, ph + 1], np.r_[y, y], 'o', ms=5, mew=.8, mec='white', color=S1); b.set_title(f'{who}: {P:.4f} days', fontsize=10.5, loc='left', color=INK, pad=5); b.set_ylim(hi + .25 * h, lo - .25 * h); b.set_xlim(0, 2); b.set_xticks([0, 1, 2]); b.grid(axis='x', color=GRID, lw=.8); b.set_axisbelow(True); b.locator_params(axis='y', nbins=4)
        ax[0, c].annotate(f'{r.id}\nG {r.G:.1f}, {len(a)} readings', (0, 1.17), xycoords='axes fraction', fontsize=10, color=SOFT, va='bottom')
    f.supylabel('Gaia G, magnitudes from the median (fainter is down)', fontsize=10.5, color=SOFT); f.supxlabel('cycles', fontsize=10.5, color=SOFT); f.tight_layout(rect=(.005, 0, 1, 1), h_pad=1.6); f.savefig(out, dpi=110); print(A[['id', 'G', 'n', 'P_ogle', 'P_gaia', 'at_ogle', 'at_gaia', 'verdict']].round(4).to_string(index=False))

def found(out, seed=2251, n=8):
    """Step 2: n stars drawn at random among the table's answers said right up to two at over 0.9, each folded at Gaia DR4's period (above) and at the one found (below), ZTF's and Gaia's own
    readings together, each group about its own level; the deeper eclipse a quarter of the way along."""
    import newp as N
    from load import load
    T = pd.read_parquet('step2/table.parquet'); T = T[T.answer.isin(['witness', 'joint']) & (T.p_two > .9) & (T.n_gaia > 0) & T.epoch_bjd_tdb.notna()]; pick = T.sample(n, random_state=seed).sort_values('period')
    G = {}
    for s_ in pick.found_in.unique(): G.update(load(f'lc/step2-{s_}'))
    f, ax = plt.subplots(2, n // 2 * 1, figsize=(3.3 * (n // 2), 5.6)) if False else plt.subplots(4, n // 2, figsize=(3.3 * (n // 2), 9.4))
    for k, r in enumerate(pick.itertuples()):
        a = N.join(G.get(r.source_id), np.load(f'ztf/{r.source_id}.npz')['a']); t = a[:, 0] + 2455197.5 - r.epoch_bjd_tdb; z = a[:, 3] >= 10; col, row = k % (n // 2), 2 * (k // (n // 2))
        for j, (P, what) in enumerate(((r.gaia_period, "Gaia DR4's period"), (r.period, 'found'))):
            b = ax[row + j, col]; ph = (t / P + .25) % 1; m = 40; bins = (ph * m).astype(int); md = np.array([np.median(a[z & (bins == i), 1]) if (z & (bins == i)).sum() > 3 else np.nan for i in range(m)])
            b.plot(ph[z], a[z, 1], 'o', ms=1.4, mew=0, color='#c9d3de', zorder=1); b.plot((np.arange(m) + .5) / m, md, 'o', ms=4, mew=.7, mec='white', color=S1, zorder=3); g = a[:, 3] == 0; b.plot(ph[g], a[g, 1], 'o', ms=3.6, mew=.6, mec='white', color=S2, zorder=2)
            lo, hi = np.nanpercentile(a[z, 1], [1, 99.5]); h = hi - lo; b.set_ylim(hi + .15 * h, lo - .15 * h); b.set_xlim(0, 1); b.set_xticks([]); b.spines['bottom'].set_visible(False); b.locator_params(axis='y', nbins=3)
            b.set_title(f'{what}: {P:.4f} d' + (f'\nG {r.g_mag:.1f}, odds {r.p_two:.2f}' if j == 0 else ''), fontsize=10, loc='left', color=INK if j else SOFT)
    f.supylabel('magnitudes from each group\'s level (fainter is down)', fontsize=10.5, color=SOFT); h = [plt.Line2D([], [], marker='o', ls='', color=S1, ms=6), plt.Line2D([], [], marker='o', ls='', color=S2, ms=6), plt.Line2D([], [], marker='o', ls='', color='#c9d3de', ms=4)]
    f.legend(h, ['ZTF, medians along one cycle', "Gaia's own G readings", 'single ZTF readings'], loc='upper left', bbox_to_anchor=(.03, .998), ncol=3, frameon=False, fontsize=10.5); f.tight_layout(rect=(.01, 0, 1, .965), h_pad=1.2); f.savefig(out, dpi=110)
    print(pick[['source_id', 'g_mag', 'gaia_period', 'period', 'p_two', 'answer', 'found_in']].to_string(index=False))


if __name__ == '__main__': {'gallery': gallery, 'tests': tests, 'aliases': aliases, 'found': found}[sys.argv[1]](sys.argv[2])
