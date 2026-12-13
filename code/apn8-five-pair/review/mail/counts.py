import re, sys, collections
out = sys.argv[1]
recs = [tuple(map(int, l.split())) for l in open(out + '/surv_all.txt') if l.strip()]
print('records', len(recs), 'distinct', len(set(recs)))
print('distinct (sid,lift) among survivors', len({(r[0],) + r[4:7] for r in recs}))
print('by sid distinct configs', collections.Counter(r[0] for r in set(recs)))
print('by sid distinct lifts', collections.Counter(s for s, *_ in {(r[0],) + r[4:7] for r in recs}))
tot = 0; totd = 0; pos = 0; posd = set()
for sid in (0, 2, 18, 19, 122, 140):
    lifts = []; withp = []
    for l in open(out + '/rand200_%d.txt' % sid):
        m = re.match(r'lift \(\s*(\d+),\s*(\d+),\s*(\d+)\): first side ok (\d) \| nonempty\s+(\d+) \| with P (\d+)', l)
        if m:
            t = tuple(map(int, m.groups()))
            lifts.append(t[:3]); withp.append(t[5])
            if t[5]: posd.add((sid,) + t[:3])
    d = len(set(lifts))
    print(sid, 'lines', len(lifts), 'distinct', d, 'lifts with P>0 (lines)', sum(1 for w in withp if w), 'sum withP', sum(withp),
          'has lift0', (0, 0, 0) in lifts, 'dups', [k for k, c in collections.Counter(lifts).items() if c > 1])
    tot += len(lifts); totd += d
print('total lines', tot, 'distinct (sid,lift)', totd, 'distinct positive lifts', len(posd))
sl = {(r[0],) + r[4:7] for r in recs}
print('survivor lifts == positive lifts in rand200:', sl == posd, sl - posd, posd - sl)
