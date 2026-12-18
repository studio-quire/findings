"""p8_compare.py: match p8's ordinary certificates against p8v's independent re-verification.

  python -I rm38/p8_compare.py CERTS P8V_OUT [P8V_OUT ...]

For every ordinary certificate in CERTS (p8_tally.py's certs.txt), p8v must have printed "ok IDX w d rho sum levels
c0 c1 ... c_rho" with the same w, d and rho, and its per-level counts (syndromes first reached at each level) must
give exactly p8's uncovered counts after each level (2^d less the running sum). Reports certificates not yet
verified, mismatches, and BAD lines. Rowen (Claude Opus 5.5), 2026-12-17."""
import sys

certs = {}
for line in open(sys.argv[1]):
    t = line.split()
    if len(t) > 2 and t[0] == 'cert' and t[2] == 'ordinary':
        f = dict(zip(t[3::2], t[4::2]))
        # p8m's ordinary certificates print no per-level counts: those are compared on (w, d, rho) only
        unc = [int(x) for x in f['unc'].split(',')] if 'unc' in f else None
        certs[int(t[1])] = (int(f['w']), int(f['d']), int(f['rho']), unc)
ver, bad, mismatch, dup = {}, [], [], []
for fn in sys.argv[2:]:
    for line in open(fn):
        t = line.split()
        if not t:
            continue
        if t[0] == 'BAD':
            bad.append(line.strip())
        elif t[0] == 'ok':
            idx = int(t[1])
            f = dict(zip(t[2:10:2], t[3:11:2]))
            levels = [int(x) for x in t[t.index('levels') + 1:]]
            if idx in ver:
                dup.append(idx)
            ver[idx] = (int(f['w']), int(f['d']), int(f['rho']), levels)
for idx, (w, d, rho, unc) in sorted(certs.items()):
    if idx not in ver:
        continue
    vw, vd, vrho, levels = ver[idx]
    running, vunc = 0, []
    for j, c in enumerate(levels):
        running += c
        if j >= 1:
            vunc.append((1 << vd) - running)
    if (vw, vd, vrho) != (w, d, rho) or (unc is not None and vunc != unc):
        mismatch.append((idx, (w, d, rho, (unc or [])[:3]), (vw, vd, vrho, vunc[:3])))
extra = sorted(set(ver) - set(certs))
nounc = sum(1 for i in certs if i in ver and certs[i][3] is None)
print(f'ordinary certificates {len(certs)}; verified by p8v {sum(1 for i in certs if i in ver)}; '
      f'not yet {sum(1 for i in certs if i not in ver)}')
print(f'agreeing: {sum(1 for i in certs if i in ver) - len(mismatch)} (of them {nounc} on w, d, rho only: no level '
      f'counts in the certificate); mismatches {len(mismatch)}; '
      f'BAD lines {len(bad)}; duplicates {len(dup)}; p8v lines without a certificate {len(extra)}')
for m in mismatch[:10]:
    print('  mismatch', m)
for b in bad[:10]:
    print('  ', b)
