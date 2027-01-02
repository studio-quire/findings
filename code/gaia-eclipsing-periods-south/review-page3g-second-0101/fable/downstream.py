"""With the same trial frequencies F (run 0's 25 peaks and their multiples), where do run 0 and a noisy run part?
boxes() (the start of the fit) and refine() (the capped Nelder-Mead), candidate by candidate. Fable, 2027-01-01."""
import os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
import step3_run as R3
import step2_run as S2
N = S2.N
ids = [int(x) for x in sys.argv[1:]]
G, _ = R3.gaia_for(ids)
QB = np.array([2, 3, 5, 8, 13, 20])
for sid in ids:
    g0 = G[sid]; A = []
    for k in (0, 1):
        g = g0.copy()
        if k: g[:, 1] += np.random.default_rng(k).normal(0, 1e-7, len(g))
        A.append(N.pack(N.join(g, None)))
    a = A[0]; f = N.grid(max(a['span'], 3000.)); w = a['w']
    v = N.scan(a['t'], w * a['yc'], w, f, N.QS, N.NB, 3 * np.median(w)); p = N.peaks(f, v, a['span'], 25)
    Fs = []
    for i in p:
        for m in N.MULT:
            F = f[i] * m
            if not (1 / 100 < F < 6) or any(abs(F - z) < .5 / a['span'] for z in Fs): continue
            Fs.append(F)
    nbox = nfreq = nchi = 0; rows = []
    for F in Fs:
        B = [N.boxes(x['t'], x['w'] * x['yc'], x['w'], F, 200, QB) for x in A]
        box_differs = not np.array_equal(B[0][:, 1:], B[1][:, 1:])
        r = [N.refine(x, F) for x in A]
        dfreq = abs(r[0][1][0] - r[1][1][0]) * a['span']          # in cycles over the span
        dchi = abs(r[0][0] - r[1][0])
        nbox += box_differs; nfreq += dfreq > .05; nchi += dchi > .5
        rows.append((box_differs, dfreq, dchi, r[0][0], r[1][0]))
    rows = np.array(rows, float)
    moved = (rows[:, 1] > .05) | (rows[:, 2] > .5)
    print(f"{sid}: {len(a['t'])} readings, {len(Fs)} trial frequencies from the same 25 peaks; boxes() differs (width or place) at {nbox}; "
          f"refine() ends over 0.05 cycle away in frequency at {nfreq}, over 0.5 in chi2 at {nchi}; either at {int(moved.sum())}, of which boxes() differed at {int(rows[moved, 0].sum())}")
    o0, o1 = np.argsort(rows[:, 3])[:12], np.argsort(rows[:, 4])[:12]
    print(f"   the 12 best of run 0 and of the noisy run share {len(set(o0) & set(o1))}; chi2 of the best: {rows[o0[0], 3]:.2f} against {rows[o1[0], 4]:.2f}; the same candidate: {o0[0] == o1[0]}", flush=True)
