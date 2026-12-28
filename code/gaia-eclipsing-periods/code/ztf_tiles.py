"""Single stars out of ZTF's public light-curve tiles (release 23, IRSA's open-data bucket on AWS), about 20 MB each (115 until 12-21 09:00). For many stars: snad.py.

IRSA asks for this route beyond about 1,000 curves; its query service takes 10 to 60 s a star. The tiles are Parquet files sorted by
position, but a row group holds 98,304 objects (up to some hundred megabytes) and carries no page index, and a library reads a row group
whole. So: the group's small columns say which rows are ours and, by adding up the readings of all rows before them, at which element
of the nested columns theirs begin; the pages of a column are then walked by their headers alone (some 100 bytes each) and only the
page or two that hold those elements are fetched and decoded.
  python ztf_tiles.py test N          N stars that the query service delivered before: the same readings?
  python ztf_tiles.py fetch SETS [k]  the sets of ztf_sample.parquet (a+b: mixed), k stars at a time, into ztf/ like ztf.fetch; or a Parquet file with source_id, ra, dec
Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21."""
import os, struct, sys, threading, time
from concurrent.futures import ThreadPoolExecutor
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq
from pyarrow import fs
from hpx import ang2pix_nest
ROOT = 'ipac-irsa-ztf/contributed/dr23/lc/hats/ztf_dr23_lc-hats'; KEEP = 'ztf'; WIDTH = {'DOUBLE': ('<f8', 8), 'FLOAT': ('<f4', 4), 'INT32': ('<i4', 4), 'INT64': ('<i8', 8)}

def again(f, *a, tries=6):
    for k in range(tries):
        try: return f(*a)
        except OSError as e:
            if k == tries - 1: raise
            time.sleep(2 ** k)

# ---- Thrift's compact form, as far as page headers need it
def varint(b, i):
    r = s = 0
    while True:
        c = b[i]; i += 1; r |= (c & 127) << s; s += 7
        if c < 128: return r, i
def zigzag(b, i): v, i = varint(b, i); return (v >> 1) ^ -(v & 1), i
def value(b, i, t):
    if t in (1, 2): return t == 1, i
    if t == 3: return b[i], i + 1
    if t in (4, 5, 6): return zigzag(b, i)
    if t == 7: return struct.unpack_from('<d', b, i)[0], i + 8
    if t == 8: n, i = varint(b, i); return b[i:i + n], i + n
    if t == 12: return struct_(b, i)
    if t in (9, 10):
        h = b[i]; i += 1; n, e = h >> 4, h & 15
        if n == 15: n, i = varint(b, i)
        out = []
        for _ in range(n): v, i = value(b, i, e); out.append(v)
        return out, i
    raise ValueError(f'type {t}')
def struct_(b, i):
    out, last = {}, 0
    while True:
        h = b[i]; i += 1
        if h == 0: return out, i
        if h >> 4: last += h >> 4
        else: last, i = zigzag(b, i)
        out[last], i = value(b, i, h & 15)

def hybrid(b, i, width, n):
    """n integers of `width` bits in Parquet's mix of runs and packed groups."""
    out = np.empty(n + 8, np.int64); k = 0; nb = (width + 7) // 8
    while k < n:
        h, i = varint(b, i)
        if h & 1: c = (h >> 1) * 8; bits = np.unpackbits(np.frombuffer(b, np.uint8, c * width // 8, i), bitorder='little').reshape(c, width); v = bits @ (1 << np.arange(width, dtype=np.int64)); i += c * width // 8; m = min(c, n - k); out[k:k + m] = v[:m]
        else: c = h >> 1; m = min(c, n - k); out[k:k + m] = int.from_bytes(b[i:i + nb], 'little'); i += nb
        k += c
    return out[:n]

class Column:
    """One nested column of one row group: elements [a, b) of it."""
    def __init__(s, f, meta): s.f, s.m = f, meta; s.dtype, s.w = WIDTH[meta.physical_type]; s.codec = pa.Codec('snappy'); assert meta.compression == 'SNAPPY'
    def header(s, off):
        for n in (300, 4000):
            b = again(s.f.read_at, n, off)
            try: h, i = struct_(b, 0); return h, i
            except IndexError: pass
        raise ValueError('page header')
    def body(s, off, h): b = again(s.f.read_at, h[3], off); assert len(b) == h[3]; return s.codec.decompress(b, h[2]).to_pybytes()
    def walk(s, b):
        """The data pages up to element b: (first element, count, where the body starts, header), by their headers alone; kept, so that a second star or object starts where the first left off."""
        if not hasattr(s, 'pages'): s.pages, s.k, s.words = [], 0, None; s.off = s.m.dictionary_page_offset if s.m.has_dictionary_page and s.m.dictionary_page_offset else s.m.data_page_offset; s.end = s.off + s.m.total_compressed_size
        while s.k < b:
            assert s.off < s.end; h, i = s.header(s.off); start = s.off + i; s.off = start + h[3]
            if h[1] == 2: s.words = (start, h); continue         # the dictionary: fetched only if a page of ours needs it
            s.pages.append((s.k, h[5][1], start, h)); s.k += h[5][1]
    def read(s, a, b):
        s.walk(b); out = []
        for k, n, start, h in s.pages:
            if k + n <= a or k >= b: continue
            d = h[5]; p = s.body(start, h); i = 0                 # a data page of the first form, n elements
            for _ in range(2): i += 4 + struct.unpack_from('<I', p, i)[0]          # how lists begin, which elements exist: skipped, since none is empty or missing (checked by the count)
            if d[2] == 0: assert len(p) - i == n * s.w, 'missing elements'; v = np.frombuffer(p, s.dtype, n, i)
            else:
                assert d[2] in (2, 8)
                if isinstance(s.words, tuple): s.words = np.frombuffer(s.body(*s.words), s.dtype)
                v = s.words[hybrid(p, i + 1, p[i], n)] if p[i] else np.repeat(s.words[:1], n)
            out.append(v[max(a - k, 0):b - k])
        v = np.concatenate(out); assert len(v) == b - a; return v

class Tiles:
    def __init__(s, keep=40): s.s3 = fs.S3FileSystem(anonymous=True, region='us-east-1', connect_timeout=20, request_timeout=60, background_writes=False); P = pd.read_csv(again(s.s3.open_input_stream, ROOT + '/partition_info.csv')); w = 4 ** (29 - P.Norder); P['lo'], P['hi'] = P.Npix.astype('int64') * w, (P.Npix.astype('int64') + 1) * w; s.P = P.sort_values('lo').reset_index(drop=True); s.lock = threading.Lock(); s.files = {}; s.keep = keep
    def file(s, t):
        path = f'{ROOT}/dataset/Norder={t.Norder}/Dir={t.Dir}/Npix={t.Npix}/part0.snappy.parquet'
        with s.lock:
            if path in s.files: return s.files[path]
        f = again(s.s3.open_input_file, path); p = again(pq.ParquetFile, f)
        with s.lock:
            if len(s.files) >= s.keep: s.files.pop(next(iter(s.files)))
            s.files[path] = (f, p); return f, p
    def star(s, ra, dec, radius=1.5, least=1):
        """Every object within the radius that has `least` readings: (hjd, mag, err, flags, filter 1 g, 2 r, 3 i), one array an object."""
        a = np.radians(np.arange(0, 360, 45)); r = radius / 3600; h = ang2pix_nest(np.r_[ra, ra + r * np.cos(a) / np.cos(np.radians(dec))] % 360, np.r_[dec, dec + r * np.sin(a)], order=29); out = []
        for k in np.unique(np.searchsorted(s.P.lo.to_numpy(), h, side='right') - 1):
            t = s.P.iloc[k]
            if not ((h >= t.lo) & (h < t.hi)).any(): continue
            f, p = s.file(t); M = p.metadata; names = [M.schema.column(i).path for i in range(M.num_columns)]; at = names.index
            for g in range(M.num_row_groups):
                G = M.row_group(g); z = G.column(at('_healpix_29')).statistics
                if not ((h >= z.min) & (h <= z.max)).any(): continue
                d = again(lambda: p.read_row_group(g, columns=['objra', 'objdec', 'nepochs', 'filterid'])).to_pandas(); hit = np.flatnonzero(np.hypot((d.objra.astype(float) - ra) * np.cos(np.radians(dec)), d.objdec.astype(float) - dec) < r)
                if not len(hit): continue
                e = np.r_[0, np.cumsum(np.maximum(d.nepochs.to_numpy(), 1))]; hit = hit[d.nepochs.to_numpy()[hit] >= least]; cols = [Column(f, G.column(at(f'lightcurve.{c}.list.element'))) for c in ('hmjd', 'mag', 'magerr', 'catflags')]
                assert cols[0].m.num_values == e[-1], 'readings don\'t add up'
                for i in hit:                                     # rows aren't in order of place inside a group: reading from the first to the last of ours cost 115 MB a star (until 12-21 08:59)
                    with ThreadPoolExecutor(4) as x: v = list(x.map(lambda c: c.read(e[i], e[i + 1]), cols))
                    out.append(np.c_[v[0] + 2400000.5, v[1], v[2], v[3], np.full(e[i + 1] - e[i], d.filterid[i])])
        return out

def curve(objs):
    """The form ztf.fetch keeps: hjd, magnitude about the object's median, error, object number, filter (0 g, 1 r, 2 i)."""
    out = []
    for a in objs:
        a = a[((a[:, 3].astype(int) & 32768) == 0) & (a[:, 2] < .3) & np.isfinite(a[:, 1])]
        if len(a) >= 10: out.append(np.c_[a[:, 0], a[:, 1] - np.median(a[:, 1]), a[:, 2], np.full(len(a), len(out)), a[:, 4] - 1])
    return np.concatenate(out) if out else np.zeros((0, 5))

def fetch(sets, workers=4):
    A = pd.read_parquet(sets) if sets.endswith('.parquet') else pd.read_parquet('ztf_sample.parquet').query('set in @sets.split("+")'); A = A.sample(frac=1, random_state=9); A = A[~np.array([os.path.exists(f'{KEEP}/{i}.npz') for i in A.source_id], bool)]; T = Tiles(); t = time.time(); n = [0]; print(time.strftime('%m-%d %H:%M'), len(A), 'stars to fetch', flush=True)
    def one(r):
        try: a = curve(T.star(r.ra, r.dec))
        except Exception as e: print('failed', r.source_id, type(e).__name__, str(e)[:120], flush=True); return
        path = f'{KEEP}/{r.source_id}.npz'; np.savez_compressed(path + f'.tmp{threading.get_ident()}.npz', a=a); os.replace(path + f'.tmp{threading.get_ident()}.npz', path); n[0] += 1
        if n[0] % 20 == 0: print(time.strftime('%H:%M'), n[0], 'fetched,', round((time.time() - t) / n[0], 1), 's each', flush=True)
    with ThreadPoolExecutor(workers) as x: list(x.map(one, A.itertuples()))
    print(time.strftime('%m-%d %H:%M'), 'done:', n[0], 'fetched', flush=True)

def test(n):
    A = pd.read_parquet('ztf_sample.parquet'); A = A[np.array([os.path.exists(f'{KEEP}/{i}.npz') for i in A.source_id])].sample(n, random_state=2); T = Tiles()
    for r in A.itertuples():
        t = time.time(); a = curve(T.star(r.ra, r.dec)); s = time.time() - t; b = np.load(f'{KEEP}/{r.source_id}.npz')['a']; k = {(round(x[0], 4), int(x[4])): x[2] for x in a}; e = [abs(k[(round(x[0], 4), int(x[4]))] - x[2]) for x in b if (round(x[0], 4), int(x[4])) in k]; last = a[:, 0].max() if len(a) else 0
        print(r.source_id, f'{s:.1f} s; readings here {len(a)}, by the service {len(b)}, of those before this release ended {int((b[:, 0] <= last).sum())}, found here {len(e)}, largest difference in the stated error {max(e, default=0):.5f}', flush=True)

if __name__ == '__main__': fetch(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 4) if sys.argv[1] == 'fetch' else test(int(sys.argv[2]))
