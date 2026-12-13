"""Section 9's counting facts, checked on the twelve known functions (for option 1 of apn/shittu440-second.md).

Claude Opus 5.5, 2026-12-11.  For each function: the radical-dimension census of its 255 components (n_k components
with dim R_b = 2k), the budget 3n_1 + 15n_2 + 63n_3 = 255, the bent count 255 - n_1 - n_2 - n_3; and, with W the
4-dimensional component space of its pair (all of whose forms are singular), the bent count in each of the 15 cosets
f + W, f not in W (Lemma 9.1 says each is even).
"""
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p440sat_core import radicals, span
from p440sat_known8 import known_configs


def main():
    for name, c in known_configs():
        R = radicals(c)
        dims = Counter(len(r) + 1 for r in R.values())          # |R_b|
        n = {k: dims.get(1 << (2 * k), 0) for k in (1, 2, 3)}
        assert 3 * n[1] + 15 * n[2] + 63 * n[3] == 255
        bent = dims.get(1, 0)
        W = set(range(16))                                      # adapted coordinates: W = <e_0..e_3>
        cos = []
        for f in range(1, 16):
            coset = [(f << 4) ^ w for w in range(16)]
            cos.append(sum(1 for b in coset if not R[b]))
        even = all(x % 2 == 0 for x in cos)
        print(f'{name}: n1 {n[1]} n2 {n[2]} n3 {n[3]}, bent {bent} (= 170 + 4 n2 + 20 n3: '
              f'{bent == 170 + 4 * n[2] + 20 * n[3]}); bent per coset of W: {cos}, all even: {even}')
        assert even


if __name__ == '__main__':
    main()
