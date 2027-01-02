"""A probe: for one star, where does the Gaia-alone search's answer under 1e-7 mag of noise part from run 0's? Prints the
scan's top peaks (the 25 solve() keeps, and the next ones), the first pass's candidates near given periods, and the final
candidates, for run 0 and a noisy run. Rowen (Claude Opus 5.5), 2027-01-01.
  runs/venv-sky/Scripts/python.exe -I sky/step3g_peaks_probe.py ID SEED P1[,P2...]"""
import os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import step3_run as R3
import step2_run as S2
from step2_known import prior
N = S2.N

sid, seed, want = int(sys.argv[1]), int(sys.argv[2]), [float(x) for x in sys.argv[3].split(",")]
G, _ = R3.gaia_for([sid]); g0 = G[sid]; R = prior()
for k in (0, seed):
    g = g0.copy()
    if k: g[:, 1] += np.random.default_rng(k).normal(0, 1e-7, len(g))
    a = N.pack(N.join(g, None)); f = N.grid(max(a['span'], 3000.)); w = a['w']
    v = N.scan(a['t'], w * a['yc'], w, f, N.QS, N.NB, 3 * np.median(w)); p = N.peaks(f, v, a['span'], 40)
    print(f"run {k}: {len(f)} frequencies, span {a['span']:.1f} d; top 40 peaks (period d, height; * past the 25 kept):")
    print("  " + "  ".join(f"{'*' if j >= 25 else ''}{1 / f[i]:.4f}:{v[i]:.3f}" for j, i in enumerate(p)))
    for P in want:
        i = np.argmin(np.abs(f - 1 / P)); lo, hi = max(i - 3, 0), i + 4
        rank = int((v > v[i]).sum())
        print(f"  near {P} d: heights {np.round(v[lo:hi], 4).tolist()}, rank of the nearest bin {rank}; multiples of kept peaks within 0.5/span: "
              + str([(round(1 / f[j], 4), m) for j in p[:25] for m in N.MULT if abs(f[j] * m - 1 / P) < .5 / a['span']]))
    S = N.solve(N.join(g, None)); C = S['cand']
    print("  final candidates (period, chi2):", [(round(1 / c[1], 4), round(c[0], 2)) for c in C[:10]])
    c = N.choose(S, R); print(f"  chosen {1 / c['freq']:.5f}, margin {c['margin']:.2f}")
