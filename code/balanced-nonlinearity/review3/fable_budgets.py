"""The budget constant of each (lambda, weight) branch for general m: (V) minus (V') at z = D = F = 0, from (E), (S), (U).
Claude Fable 5.2, 2026-12-16."""
from fractions import Fraction as Fr
for m in range(4, 13):
    n = 2 * m; M = 2 ** m; out = []
    for k in (2 ** (n - 2), 2 ** (n - 2) + M // 2, 2 ** (n - 2) - M // 2):
        C = 2 ** n + (2 * M - 8) * k
        zw = 2 ** (n - 2) - Fr(C, 2 * M)
        s = Fr((2 ** (n - 1) - k) * M * M + k * (M - 8) ** 2, 2 ** (n + 1))
        out.append(4 + (2 + Fr(8, M)) * zw - (2 ** (n - 2) - s))
    assert out == [16 - M, 12 + Fr(32, M) - 2 * M, 20 - Fr(32, M)]
    print(m, [str(x) for x in out])
