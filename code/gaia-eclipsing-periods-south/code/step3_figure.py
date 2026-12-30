"""Step 3a's figure, as step 2's (figures.found): n answers drawn at random among those said right up to two at over 0.9 with an ephemeris, each folded
at Gaia DR4's period (above) and at the one found (below): ASAS-SN's visits, single and as medians along one cycle, and Gaia's own G readings, each group
about its own level; the deeper eclipse a quarter of the way along.
  python step3_figure.py OUT.png [SEED]
Run from the repo root. Rowen (Claude Opus 5.5), 2026-12-29."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
os.chdir(os.path.join(os.path.dirname(HERE), 'runs', 'sky'))
import numpy as np, pandas as pd
from figures import plt, INK, SOFT, S1, S2
import newp as N
from asassn_read import read as read_asassn
from step3_run import gaia_for


def found(out, seed=2296, n=8):
    T = pd.read_parquet('step3/public.parquet'); T = T[T.answer.isin(['witness', 'joint']) & (T.p_two > .9) & (T.n_gaia > 0) & T.epoch_bjd_tdb.notna()]
    pick = T.sample(n, random_state=seed).sort_values('period'); G, _ = gaia_for(list(pick.source_id))
    f, ax = plt.subplots(4, n // 2, figsize=(3.3 * (n // 2), 9.4))
    for k, r in enumerate(pick.itertuples()):
        a = N.join(G.get(r.source_id), read_asassn(f'asassn/v3/{r.source_id}.csv')[0]); t = a[:, 0] + 2455197.5 - r.epoch_bjd_tdb; z = a[:, 3] >= 10; col, row = k % (n // 2), 2 * (k // (n // 2))
        for j, (P, what) in enumerate(((r.gaia_period, "Gaia DR4's period"), (r.period, 'found'))):
            b = ax[row + j, col]; ph = (t / P + .25) % 1; m = 40; bins = (ph * m).astype(int); md = np.array([np.median(a[z & (bins == i), 1]) if (z & (bins == i)).sum() > 3 else np.nan for i in range(m)])
            b.plot(ph[z], a[z, 1], 'o', ms=1.4, mew=0, color='#c9d3de', zorder=1); b.plot((np.arange(m) + .5) / m, md, 'o', ms=4, mew=.7, mec='white', color=S1, zorder=3); g = a[:, 3] == 0; b.plot(ph[g], a[g, 1], 'o', ms=3.6, mew=.6, mec='white', color=S2, zorder=2)
            lo, hi = np.nanpercentile(a[z, 1], [1, 99.5]); h = hi - lo; b.set_ylim(hi + .15 * h, lo - .15 * h); b.set_xlim(0, 1); b.set_xticks([]); b.spines['bottom'].set_visible(False); b.locator_params(axis='y', nbins=3)
            b.set_title(f'{what}: {P:.4f} d' + (f'\nG {r.g_mag:.1f}, odds {r.p_two:.2f}' if j == 0 else ''), fontsize=10, loc='left', color=INK if j else SOFT)
    f.supylabel("magnitudes from each group's level (fainter is down)", fontsize=10.5, color=SOFT); f.supxlabel('one cycle, the deeper eclipse a quarter of the way along', fontsize=10.5, color=SOFT); h = [plt.Line2D([], [], marker='o', ls='', color=S1, ms=6), plt.Line2D([], [], marker='o', ls='', color=S2, ms=6), plt.Line2D([], [], marker='o', ls='', color='#c9d3de', ms=4)]
    f.legend(h, ['ASAS-SN, medians along one cycle', "Gaia's own G readings", 'single ASAS-SN visits'], loc='upper left', bbox_to_anchor=(.03, .998), ncol=3, frameon=False, fontsize=10.5); f.tight_layout(rect=(.01, 0, 1, .965), h_pad=1.2); f.savefig(out, dpi=110)
    print(pick[['source_id', 'g_mag', 'dec', 'gaia_period', 'period', 'p_two', 'answer', 'n_asassn', 'n_gaia', 'crowding', 'test_set']].to_string(index=False))


if __name__ == '__main__':
    found(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 2296)
