# Table V (read from the page image p34) against B-4-7-7.dat catalogue lines and the bundle's p26/reps.txt
import sys
T = {1:[15,23,51,54,60,61,83,91,92,101,103,106,127], 1000:[27,29,45,54,55,79,85,99,120,127],
     1303:[45,53,55,58,79,86,89,99,127], 1304:[45,46,55,58,79,86,89,99,127], 1355:[15,29,54,55,57,79,85,99,127],
     1362:[27,29,45,54,55,79,85,99,127], 1538:[31,54,57,78,85,99,127], 1547:[27,29,31,46,53,77,99,127]}
def masks(line):
    s = line.strip().split('=',1)[1]
    return sorted(sum(1 << (ord(c)-97) for c in t) for t in s.split('+') if t)
cat = [l for l in open(sys.argv[1]) if l.strip()]
reps = [l for l in open(sys.argv[2]) if l.strip()]
print('catalogue lines', len(cat))
for k,(i,m) in enumerate(sorted(T.items())):
    print(i, 'catalogue == Table V:', masks(cat[i-1])==m, '| reps.txt line', k, '== Table V:', masks(reps[k])==m)
import collections
