"""Tally of search A's step 3 (m5a cover5 output): COMPLETE only when every one of the representatives has a REP
line, every 5-space found was decided, and every decision was plain UNSAT; otherwise INCOMPLETE or a list of what
needs a look (NOTE lines: solids in A6, an APN space, A6 too big, invalid input; any 5-space that failed the DDR
recheck).
  python apn/m5a_tally.py runs/m5a/b3u.txt runs/m5a/out5.txt
Rowen (Claude Opus 5.5), 2026-12-13."""
import sys

reps = sum(1 for l in open(sys.argv[1]) if l.startswith('B3 '))
done, notes, starts, bad = {}, [], 0, []
for line in open(sys.argv[2]):
    a = line.split()
    if not a:
        continue
    if a[0] == 'REP':
        d = {a[i]: a[i + 1] for i in range(2, len(a) - 1, 2)}
        need = ('type', 'L', 'n5', 'decided', 'unsat', 'solids_not_apn', 'APN', 'big', 'invalid', 'notddr', 'badme', 'hash', 'sec')
        if len(a) != 2 + 2 * len(need) or any(k not in d for k in need) or not line.endswith('\n'):
            bad.append(line.rstrip('\n'))          # cut short (a power failure mid-write): not a finished representative
            continue
        done[int(a[1])] = d
    elif a[0] == 'NOTE':
        notes.append(line.strip())
    elif line.startswith('# start'):
        starts += 1
tot = {k: 0 for k in ('n5', 'decided', 'unsat', 'solids_not_apn', 'APN', 'big', 'invalid', 'notddr', 'badme')}
for d in done.values():
    for k in tot:
        tot[k] += int(d.get(k, 0))
secs = sum(float(d.get('sec', 0)) for d in done.values())
print(f'representatives done {len(done)} of {reps} (starts {starts}); 5-spaces {tot["n5"]:,}, decided {tot["decided"]:,}, '
      f'UNSAT {tot["unsat"]:,}; thread-seconds {secs:,.0f}')
print('  other outcomes:', {k: v for k, v in tot.items() if k not in ('n5', 'decided', 'unsat')}, '| NOTE lines', len(notes))
for n in notes[:20]:
    print('  ', n)
if bad:
    print(f'  malformed REP lines (not counted): {len(bad)}', bad[:3])
clean = tot['decided'] == tot['n5'] == tot['unsat'] and not notes and all(tot[k] == 0 for k in ('solids_not_apn', 'APN', 'big', 'invalid', 'notddr', 'badme'))
if len(done) == reps and clean:
    print('COMPLETE: every DDR 5-space over every representative decided, none lies in an APN space')
elif not clean:
    print('LOOK: something other than plain UNSAT (above)')
else:
    print(f'INCOMPLETE: {reps - len(done)} representatives to go')
