"""Fable, 12-30: step3f_freeze.simulate on the default rules (nothing written), the freeze list's files, and two numbers the
simulation doesn't give: criterion 2's failure rate if development's shortfall is real, and criterion 1's with OGLE's
mistakes at development's own rate (3 of 106) instead of 3a's 0.018."""
import os, sys, json
OUT = os.path.dirname(os.path.abspath(__file__)); SKY = os.path.abspath(os.path.join(OUT, "..", "..", "..")); sys.path.insert(0, SKY)
import numpy as np
import step3f_freeze as FZ
miss = [f for f in FZ.FILES if not os.path.exists(os.path.join(FZ.ROOT, f))]
print("freeze list:", len(FZ.FILES), "files; missing now:", miss)
R = dict(answers="ii", witness_p_two=.98, joint_p_two=.97, share_shift=dict(witness=0., joint=0.), wide=False)
S = FZ.simulate(R); print(json.dumps(S, indent=1))
import step3f_dev as DV
disk = DV.load("disk"); pw = disk[disk.kind == "witness"].p_right.dropna().to_numpy(); n = S["sizes"]["test3f_witness"]
rng = np.random.default_rng(1)
for label, k in (("stated odds true", 1.), ("half development's shortfall (found = 0.968 said)", .968), ("development's shortfall real (found = 0.936 said)", .802 / .857)):
    f = np.mean([FZ.thirds_fail(s := rng.choice(pw, n), (rng.random(n) < k * s).astype(float), True, rng) for _ in range(4000)])
    print(f"c2, {n} answers, {label}: fails {f:.0%}")
nt, nn = S["sizes"]["test3f_witness"], S["sizes"]["north3f_witness"]
for p in (1., .99, .98):
    for eo in (.018, 3 / 106):
        a = rng.binomial(nt, p * (1 - eo), 200000) + rng.binomial(nn, p * (1 - .005), 200000)
        print(f"c1, true accuracy {p}, OGLE's mistakes {eo:.3f}, ZTF's 0.005: raw under 0.97 {(a / (nt + nn) < .97).mean():.0%}")
