"""For every class pair that passes nfh.py's counting test (T = 41 for odd f, 42 for even), the tight levels: thresholds
R with #{phi1 <= R} = #{phi2 >= T - R}, where any affine bijection sigma of the 15-dim form space with
phi1(g) + phi2(sigma g) >= T for all g must map A_R = {phi1 <= R} onto B_R = {phi2 >= T - R} (and so the complements
onto each other). sigma affine => A_R and B_R have the same affine dimension (span of differences), and the same
holds for the complements. A pair with a mismatch at any tight level is excluded. (Rowen, 2026-12-20.)
usage: runs/venv/Scripts/python.exe rho27/tight_all.py"""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nfh as F   # noqa: E402


def adim(codes):
    """Affine dimension of a set of 15-bit codes (rank of differences from one element)."""
    codes = list(codes)
    if not codes:
        return -1
    base, basis = codes[0], []
    for v in codes[1:]:
        v ^= base
        for b in basis:
            v = min(v, v ^ b)
        if v:
            basis.append(v)
            if len(basis) == 15:
                break
    return len(basis)


def main():
    info = json.load(open('runs/rho27/profiles.json'))
    hits = json.load(open('runs/rho27/counting.json'))
    prof = {}
    def phi(k):
        if k not in prof:
            prof[k] = F.profile(F.tt(info[k]['anf']))
        return prof[k]
    out = []
    for T in ('41', '42'):
        seen = set()
        for i, j, a, b, mm in hits[T]:
            key = (min(i, j), max(i, j))
            if key in seen:
                continue                              # sigma^-1 handles the reversed order
            seen.add(key)
            p1, p2 = phi(i), phi(j)
            v1, v2 = np.unique(p1), np.unique(p2)
            tight, verdict = [], 'not excluded by this test'
            for R in v1:
                n1 = int((p1 <= R).sum())
                n2 = int((p2 >= int(T) - R).sum())
                if n1 == n2 and 0 < n1 < 32768:
                    A = np.nonzero(p1 <= R)[0]; B = np.nonzero(p2 >= int(T) - R)[0]
                    Ac = np.nonzero(p1 > R)[0]; Bc = np.nonzero(p2 < int(T) - R)[0]
                    dA, dB, dAc, dBc = adim(A), adim(B), adim(Ac), adim(Bc)
                    tight.append({'R': int(R), 'n': n1, 'dimA': dA, 'dimB': dB, 'dimAc': dAc, 'dimBc': dBc})
                    if dA != dB or dAc != dBc:
                        verdict = f'EXCLUDED at R = {int(R)} (affine dims {dA} / {dB}, complements {dAc} / {dBc})'
            out.append({'T': int(T), 'pair': [i, j], 'nl2': [a, b], 'tight': tight, 'verdict': verdict})
            print(f'T={T} classes {i} ({a}) and {j} ({b}): tight levels ' + '; '.join(
                f"R={t['R']} n={t['n']} dims {t['dimA']}/{t['dimB']} compl {t['dimAc']}/{t['dimBc']}" for t in tight) + f' => {verdict}')
    json.dump(out, open('runs/rho27/tight_all.json', 'w'), indent=1)


if __name__ == '__main__':
    main()
