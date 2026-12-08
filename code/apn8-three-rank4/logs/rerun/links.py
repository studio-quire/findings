# Hard links, in the unpacked folder U, to the inputs the bundle doesn't carry (read only by the reruns): the
# published lists, search B's two converted inputs, the two repositories of [9], Kuznetsov's json, Langevin's file.
import os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
U = os.path.join(R, 'runs', 'bundle-r3', 'U')


def link(rel):
    dst = os.path.join(U, *rel.split('/'))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst):
        os.link(os.path.join(R, *rel.split('/')), dst)


for f in ('apn_8bit.txt', 'blp22_8bit.txt', 'yuperrin_qam.txt', 'yuwangli_qam.txt', 'new_apns.txt'):
    link('runs/known/' + f)
link('runs/r3b/sboxu_extra.txt'); link('runs/r3b/bgp_quad.bin')
n8 = 'runs/bellini8/quadratic-apn-classes-n8-n10/n8'
for i in range(256):
    link(n8 + '/luts/%02x.tsv' % i)
for x in '0123456789abcdef':
    link(n8 + '/classes/part_%s.tsv' % x)
link('runs/bellini8/apn8-quadratic-classes/symmetric/symmetric_group_orders.txt')
link('runs/bellini8/apn8-quadratic-classes/symmetric/results/symmetric_classes_bgp26.tsv')
link('runs/known/kuznetsov/x/KuznetsovKarazin-apn-gb-search-0eb33af/data/apn_all.json')
link('runs/known/langevin/apn-11888039-may-2025-8.txt.gz')
print('links made')
