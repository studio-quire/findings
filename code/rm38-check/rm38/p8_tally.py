"""p8_tally.py: read p8's main-run chunk files and check the run is whole and what it found.

  python -I rm38/p8_tally.py OUTDIR [CLASSES]

Checks: every chunk file ends with its "end chunk" line and covers its line range; every line of the class file has
exactly one "cls" line; every exact quartic has exactly one "cert" line; the 11 cubic classes and 0 are skipped.
Prints the certificates by kind and by (w, d, rho), the nl2 distribution, the classes left without a certificate,
and writes OUTDIR/../certs.txt (all cert lines, by class index) and none.txt (the indices without one).
Rowen (Claude Opus 5.5), 2026-12-17."""
import collections, glob, hashlib, os, re, sys

outdir = sys.argv[1]
classes_fn = sys.argv[2] if len(sys.argv) > 2 else 'runs/rm38/langevin/B-3-4-7.dat'
classes = [l.strip() for l in open(classes_fn) if l.strip()]
print('class file', classes_fn, 'sha256', hashlib.sha256(open(classes_fn, 'rb').read()).hexdigest())
EXPECTED_SKIPS = set(range(11)) | {68442}  # the 11 cubic classes and 0, in B-3-4-7.dat as published (12-17)
problems = []
headers = collections.Counter()
cls_lines = collections.defaultdict(list)
cert_lines = collections.defaultdict(list)
times = {}
chunks = sorted(glob.glob(os.path.join(outdir, 'chunk*.txt')))
seen_ranges = []
for fn in chunks:
    text = open(fn).read().splitlines()
    m = re.match(r'chunk (\d+) lines (\d+)\.\.(\d+) plan (\S+) build (.+) sec ([\d.]+)$', text[0])
    if not m:
        problems.append(f'{fn}: bad header')
        continue
    ch, lo, hi = int(m.group(1)), int(m.group(2)), int(m.group(3))
    headers[(m.group(4), m.group(5))] += 1
    if os.path.basename(fn) != f'chunk{ch:04d}.txt':
        problems.append(f'{fn}: header says chunk {ch}')
    if text[-1] != f'end chunk {ch}':
        problems.append(f'{fn}: no end line')
    seen_ranges.append((lo, hi))
    for line in text[1:-1]:
        t = line.split()
        if ' error' in line or 'TOTAL-MISMATCH' in line:
            problems.append(f'{fn}: {line[:80]}')
        if t[0] == 'cls':
            idx = int(t[1])
            if not lo <= idx <= hi:
                problems.append(f'{fn}: class {idx} outside {lo}..{hi}')
            cls_lines[idx].append(line)
        elif t[0] == 'cert':
            cert_lines[int(t[1])].append(line)
        elif t[0] == 'time':
            times[int(t[1])] = float(t[2])
        else:
            problems.append(f'{fn}: unexpected line {line[:60]}')
covered = sorted(seen_ranges)
nxt = 0
for lo, hi in covered:
    if lo != nxt:
        problems.append(f'range gap or overlap at {nxt} (next chunk starts {lo})')
    nxt = hi + 1
complete = nxt == len(classes)
kinds = collections.Counter()
wdr = collections.Counter()
nl2 = collections.Counter()
none, lemma7, errors = [], [], []
for i, anf in enumerate(classes):
    cl = cls_lines.get(i, [])
    if len(cl) > 1:
        problems.append(f'class {i}: {len(cl)} cls lines')
    if not cl:
        if complete:
            problems.append(f'class {i}: no cls line')
        continue
    t = cl[0].split()
    if t[2] == 'skip':
        if i in cert_lines:
            problems.append(f'class {i}: skipped but has a cert')
        if i not in EXPECTED_SKIPS:
            problems.append(f'class {i}: skipped but not one of the 12 non-quartic lines')
        kinds['skip deg ' + t[4]] += 1
        continue
    if i in EXPECTED_SKIPS:
        problems.append(f'class {i}: expected a skip')
    if t[2] == 'error':
        errors.append(i)
        continue
    nl2[int(t[3])] += 1
    if 'TOTAL-MISMATCH' in cl[0]:
        problems.append(f'class {i}: scan total mismatch')
    ce = cert_lines.get(i, [])
    if len(ce) != 1:
        problems.append(f'class {i}: {len(ce)} cert lines')
        continue
    c = ce[0].split()
    kinds[c[2]] += 1
    if c[2] == 'ordinary':
        f = dict(zip(c[3::2], c[4::2]))
        w, d, rho = int(f['w']), int(f['d']), int(f['rho'])
        wdr[(w, d, rho)] += 1
        if w + 2 * rho > 54 or int(f['sum']) != w + 2 * rho:
            problems.append(f'class {i}: ordinary with sum > 54')
        unc = [int(x) for x in f['unc'].split(',')]
        if len(unc) != rho or unc[-1] != 0 or any(u <= 0 for u in unc[:-1]) or unc != sorted(unc, reverse=True):
            problems.append(f'class {i}: uncovered counts {f["unc"]} do not fit rho {rho}')
    elif c[2] == 'lemma7':
        lemma7.append(i)
    elif c[2] == 'none':
        none.append(i)
print(f'chunk files {len(chunks)}; class lines covered 0..{nxt - 1} of {len(classes)}: {"complete" if complete else "INCOMPLETE"}')
print('plans and builds in chunk headers', dict(headers))
if len(headers) > 1:
    problems.append(f'chunk files from {len(headers)} plans or builds')
print('kinds', dict(kinds))
print('ordinary by (w, d, rho):', dict(sorted(wdr.items())))
print('nl2 distribution', dict(sorted(nl2.items())))
print('lemma7', len(lemma7), lemma7[:20])
print('none', len(none), none[:40])
print('errors', len(errors), errors[:20])
if times:
    print(f'time per class: mean {sum(times.values()) / len(times):.2f} s, max {max(times.values()):.2f} s, total {sum(times.values()) / 3600:.2f} h')
print('problems', len(problems))
for p in problems[:30]:
    print('  ', p)
base = os.path.dirname(os.path.normpath(outdir))
with open(os.path.join(base, 'certs.txt'), 'w') as f:
    for i in sorted(cert_lines):
        for line in cert_lines[i]:
            f.write(line + '\n')
with open(os.path.join(base, 'none.txt'), 'w') as f:
    for i in none:
        f.write(f'{i}\n')
