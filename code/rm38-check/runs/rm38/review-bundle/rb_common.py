"""Reviewer's own helpers (Fable 5.2, 2026-12-17). No code shared with rm38/."""
def parse(s, n=7):
    """ANF string -> set of monomial masks (letter a = bit 0)."""
    if '=' in s: s = s.split('=', 1)[1]
    ms = set()
    for t in s.strip().split('+'):
        t = t.strip()
        if t in ('', '0'): continue
        m = 0
        if t != '1':
            for ch in t:
                k = ord(ch) - 97
                assert 0 <= k < n and not m >> k & 1, t
                m |= 1 << k
        ms ^= {m}
    return ms
def tt(ms, n=7):
    """truth table as a Python int: bit x = f(x)."""
    v = 0
    for x in range(1 << n):
        b = 0
        for m in ms:
            if x & m == m: b ^= 1
        v |= b << x
    return v
def deg(ms): return max((bin(m).count('1') for m in ms), default=-1)
def anf_of_tt(v, n=7):
    a = [(v >> x) & 1 for x in range(1 << n)]
    for i in range(n):
        for x in range(1 << n):
            if x >> i & 1: a[x] ^= a[x ^ (1 << i)]
    return {m for m in range(1 << n) if a[m]}
