"""The (16,13) pair left by the counting test (nfh.py): h3 = bcd+ace+abf, h178 = ace+bce+bde+abde+bcf+abcf+adf+abcdef.
Any f = f1 || f2 with nl2(f) >= 41 and halves in these classes matches the quadratic forms of the two halves by an
affine bijection sigma(g) = (g + q2) o M^-1 of the 15-dimensional space of homogeneous quadratic forms; the counting
test is tight, so sigma maps U = {g: nl(h3 + g) = 28} onto V = {g: nl(h178 + g) <= 15}. Is each an affine subspace?
usage: runs/venv/Scripts/python.exe rho27/tight.py"""
import json, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nfh as F   # noqa: E402


def form_set(h, pred):
    nl = F.profile(h)
    return [int(c) for c in np.nonzero(pred(nl))[0]]          # codes: bit b = coefficient of pairs[b]


def affine_report(S, name):
    S = sorted(set(S))
    base = S[0]
    diffs = [s ^ base for s in S]
    # rank of the differences over F2 (15-bit vectors)
    basis = []
    for v in diffs:
        for b in basis:
            v = min(v, v ^ b)
        if v:
            basis.append(v)
    dim = len(basis)
    closed = len(S) == 2 ** dim
    print(f'{name}: {len(S)} forms, differences span dimension {dim}; affine subspace: {closed}')
    return closed, dim, basis


def main():
    h3, h178 = F.tt('bcd+ace+abf'), F.tt('ace+bce+bde+abde+bcf+abcf+adf+abcdef')
    U = form_set(h3, lambda nl: nl == 28)
    V = form_set(h178, lambda nl: nl <= 15)
    V13 = form_set(h178, lambda nl: nl == 13)
    W16 = form_set(h3, lambda nl: nl == 16)
    W25 = form_set(h178, lambda nl: nl == 25)
    print('U (h3 + g bent):', len(U), ' V (nl(h178 + g) <= 15):', len(V), ' of which 13:', len(V13))
    cu = affine_report(U, 'U'); cv = affine_report(V, 'V')
    affine_report(V13, 'V13'); affine_report(W16, 'W16 = {nl(h3+g) = 16}'); affine_report(W25, 'W25 = {nl(h178+g) = 25}')
    json.dump({'U': U, 'V': V, 'V13': V13, 'W16': W16, 'W25': W25}, open('runs/rho27/tight-sets.json', 'w'))


if __name__ == '__main__':
    main()
