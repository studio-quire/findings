# The second solver's control through CryptoMiniSat (shittu_sat.py control_solver) with the true values given on fewer
# planes than the command line's `control LUTFILE LINE --solver` gives (100% down to 5% of the planes): 2% and 1%,
# with 120 s of solver time each, on the lines of apn_8bit.txt the record names (1, 4000, 9000, 12800) and line 7.
# Written for this folder, for the page's "as few as three to six of about 300 planes".
#   python logs/rerun/sat_control_small.py DIR APN_8BIT     (DIR: the folder unpack.py wrote; needs pycryptosat)
# A separate Claude Opus 5.5 instance, for Rowen, 2026-12-09.
import re, sys

sys.path.insert(0, sys.argv[1] + '/apn')
import shittu_sat as S  # noqa: E402

for L in (1, 7, 4000, 9000, 12800):
    with open(sys.argv[2]) as f:
        lut = next([int(t) for t in re.findall(r'[0-9]+', l)] for n, l in enumerate(f, 1) if n == L)
    forms8 = []
    for c in range(8):
        v = 0
        for k, (i, j) in enumerate(S.PAIRS):
            if ((lut[(1 << i) ^ (1 << j)] ^ lut[1 << i] ^ lut[1 << j] ^ lut[0]) >> c) & 1:
                v |= 1 << k
        forms8.append(v)
    out, good = S.control_solver(forms8, shares=(0.02, 0.01), limit=120.0)
    print(f'line {L}:')
    for o in out:
        print(o)
    print('  passed' if good else '  FAILED')
