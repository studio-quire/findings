"""Exact binomials for draft 2's marks: criterion 1 pooled at 0.97 raw with north3f's truth error; the fallback's
threshold (at least 10 agreeing joint answers, fewer than 90% right up to two)."""
import numpy as np
from scipy.stats import binom
def pooled_fail(n1, p1, n2, p2, mark=0.97):
    n = n1 + n2; need = int(np.ceil(mark * n - 1e-9))          # right answers needed
    a, b = binom.pmf(np.arange(n1 + 1), n1, p1), binom.pmf(np.arange(n2 + 1), n2, p2)
    return np.convolve(a, b)[:need].sum()
print("Criterion 1: chance the pooled raw rate falls under 0.97; test3f's witness at p, north3f's at p*(1-e)")
print("  sizes (test3f, north3f)   p     e=0     e=0.01  e=0.02  | north3f alone under 0.97: e=0, 0.01, 0.02")
for n1, n2 in ((100, 80), (80, 100), (120, 60), (60, 60)):
    for p in (0.984, 0.98, 0.96):
        f = [pooled_fail(n1, p, n2, p * (1 - e)) for e in (0, .01, .02)]
        g = [pooled_fail(0, p, n2, p * (1 - e)) for e in (0, .01, .02)]
        print(f"  ({n1:3d},{n2:3d})              {p:.3f} " + " ".join(f"{x:7.3f}" for x in f) + "  | " + " ".join(f"{x:6.3f}" for x in g))
print("\nThe same with north3f's mark at 0.96 and test3f's at 0.97, pooled as a count of misses allowed")
for n1, n2 in ((100, 80), (80, 100), (120, 60), (60, 60)):
    allowed = int(np.floor(0.03 * n1 + 0.04 * n2 + 1e-9))
    for p in (0.984, 0.98, 0.96, 0.95):
        out = []
        for e in (0, .01, .02):
            a, b = binom.pmf(np.arange(n1 + 1), n1, 1 - p), binom.pmf(np.arange(n2 + 1), n2, 1 - p * (1 - e))
            out.append(np.convolve(a, b)[allowed + 1:].sum())
        print(f"  ({n1:3d},{n2:3d}) allowed {allowed}   {p:.3f} " + " ".join(f"{x:7.3f}" for x in out))
print("\nFallback: P(fewer than 90% of n right) by the true rate")
print("   n   misses to trigger   " + "  ".join(f"p={p}" for p in (0.97, 0.95, 0.90, 0.85, 0.80, 0.70)))
for n in (10, 12, 15, 20, 25, 30, 40):
    k = int(np.ceil(0.9 * n - 1e-9)) - 1                      # most right answers that still trigger
    print(f"  {n:3d}   {n - k:2d}                 " + "  ".join(f"{binom.cdf(k, n, p):6.3f}" for p in (0.97, 0.95, 0.90, 0.85, 0.80, 0.70)))
print("\nCriterion 3 (shortfall past 5 points and 2 se, exact binomial at 0.025 under 20) at stated 0.97: P(fail) by true rate")
for n in (5, 10, 15, 19, 25, 40):
    if n < 20: k = max([k for k in range(-1, n + 1) if binom.cdf(k, n, 0.97) < 0.025 and k / n < 0.92] or [-1])
    else: k = int(np.floor(n * min(0.92, 0.97 - 2 * np.sqrt(0.97 * 0.03 / n)) - 1e-9))
    print(f"  {n:3d}  fails at {n - k} misses or more: " + "  ".join(f"p={p}: {binom.cdf(k, n, p):.3f}" for p in (0.97, 0.90, 0.85, 0.80, 0.70)))
