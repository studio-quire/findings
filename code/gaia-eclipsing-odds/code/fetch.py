"""Download the files of one Gaia DR4 bulk folder (its _data_file_sizes.txt names them), four at a time, checking sizes."""
import concurrent.futures as cf, os, sys, time, urllib.request
BASE, OUT = 'https://gaia-dr4.eu-1.cdn77-storage.com/Gaia/gdr4/' + sys.argv[1], sys.argv[2]
def get(url, tries=5):
    for k in range(tries):
        try: return urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'research-script/1.0'}), timeout=120).read()
        except Exception as e:
            if k == tries - 1: raise
            time.sleep(5 * 2 ** k)
L = [l.split() for l in get(BASE + '/_data_file_sizes.txt').decode().splitlines() if l.strip()]
def one(x):
    p, n = os.path.join(OUT, x[0][2:]), int(x[1])
    if os.path.exists(p) and os.path.getsize(p) == n: return 0
    b = get(BASE + x[0][1:]); assert len(b) == n, (x, len(b))
    os.makedirs(os.path.dirname(p), exist_ok=True); open(p + '.tmp', 'wb').write(b); os.replace(p + '.tmp', p); return n
t = time.time()
with cf.ThreadPoolExecutor(4) as ex: got = sum(ex.map(one, L))
print(len(L), 'files,', round(got / 1e6), 'MB fetched in', round(time.time() - t), 's')
