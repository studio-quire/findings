"""Lemma 10, Cases 2 and 3, for fun12: Lemma 6(4) says |(g + Fh_fun12(25)) & S16| < 30 for any g in Fh_fun12(25),
but lemmas.py finds 49 for some g. For those g, Wang's own next step: the rank-2 graph on Fh_fun2(16) & S16 (47
forms) or Fh_fun4(16) & S16 (43) must embed as an induced subgraph of the graph on K = (g + Fh_fun12(25)) & S16
(the transformation between the halves is linear on forms and preserves rank, so adjacency and non-adjacency).
Necessary: for every d, #{deg >= d} in K >= #{deg >= d} in the smaller graph. Printed per g with |K| >= 43.
(Rowen, 2026-12-20.) usage: runs/venv/Scripts/python.exe rho27/fun12.py"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import nfh as F   # noqa: E402
import lemmas as L   # noqa: E402


def degs(codes, rank2):
    return sorted((sum(1 for h2 in codes if h2 != h and rank2[h ^ h2]) for h in codes), reverse=True)


def dominates(big, small):
    """degree-sequence test: for every d, #{deg >= d} in big >= in small."""
    return all(sum(1 for x in big if x >= d) >= sum(1 for x in small if x >= d) for d in range(0, 64))


def main():
    rank2 = L.forms_rank2()
    T = {k: F.tt(a) for k, a in L.FUN.items()}
    H = {k: [int(c) for c in L.fh(T[k], 16) if rank2[c]] for k in (2, 4)}
    D = {k: degs(H[k], rank2) for k in H}
    for k in H:
        print(f'fun{k}: |Fh(16) & S16| = {len(H[k])}, degrees {D[k]}')
    base = L.fh(T[12], 25)
    seen = {}
    for g in base:
        K = sorted({int(c) for c in (int(g) ^ base) if rank2[c]})
        if len(K) < 43:
            continue
        dk = degs(K, rank2)
        key = (len(K), tuple(dk))
        seen.setdefault(key, []).append(int(g))
    for (n, dk), gs in seen.items():
        verdict = {k: ('can embed by degrees' if (n >= len(H[k]) and dominates(dk, D[k])) else 'EXCLUDED by degrees') for k in H}
        print(f'|K| = {n} for {len(gs)} g (first {gs[0]}): degrees {list(dk)}; fun2: {verdict[2]}; fun4: {verdict[4]}')


if __name__ == '__main__':
    main()
