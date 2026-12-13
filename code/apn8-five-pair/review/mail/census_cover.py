# Does the union of the three census inputs hold every class of the database, by its source labels?  claude-fable-5-2
import glob, sys, collections
db = sys.argv[1]
n = 0; M = collections.Counter(); cover = collections.Counter(); srcs = collections.Counter(); status = collections.Counter()
for path in sorted(glob.glob(db + '/classes/part_*.tsv')):
    for line in open(path):
        t = line.rstrip('\n').split('\t')
        if t[0] == 'inv': continue
        n += 1; M[int(t[1])] += 1; status[t[2]] += 1
        s = set(t[3].split(','))
        for x in s: srcs[x] += 1
        pub = bool(s - {'bellini26', 'langevin25'})
        cover[(pub, 'bellini26' in s, 'langevin25' in s)] += 1
print('classes', n, 'M', dict(sorted(M.items())), 'status', dict(status))
print('sources', dict(srcs))
print('(published, table, langevin):', dict(cover))
print('classes with none of the three:', cover[(False, False, False)])
