"""Review 2b: step2_test.py's paths for `tess` and `outside`, which no development run has exercised, run on the development stars dressed as those sets (OGLE's period standing in for TESS's and ASAS-SN's)
in a folder of their own, with three workers. Nothing of the real sets is read. Run from runs/sky with PYTHONPATH=../../sky:  python f_dry.py tess|outside"""
import os, sys, shutil, glob, textwrap, multiprocessing
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np, pandas as pd

if __name__ == '__main__':
    name = sys.argv[1]; here = os.getcwd(); dry = os.path.join(here, 'review-step2b', 'dry'); os.makedirs(os.path.join(dry, 'step2'), exist_ok=True); os.makedirs(os.path.join(dry, 'ztf'), exist_ok=True)
    K = pd.read_parquet('step2/known.parquet'); col = 'tess_period' if name == 'tess' else 'asassn_period'; K[col] = K.ogle_period if name == 'tess' else [float(f'{p:.5g}') for p in K.ogle_period]
    K.to_parquet(os.path.join(dry, 'step2', f'{name}.parquet'), index=False); shutil.copy('step2/run-known.parquet', os.path.join(dry, 'step2', f'run-{name}.parquet')); shutil.copy('step2/odds.json', os.path.join(dry, 'step2', 'odds.json'))
    lc = os.path.join(dry, 'lc', f'step2-{name}'); os.makedirs(lc, exist_ok=True)
    for f in glob.glob('lc/step2/part-*.csv'): shutil.copy(f, lc)
    for i in K.source_id:
        if os.path.exists(f'ztf/{i}.npz') and not os.path.exists(os.path.join(dry, 'ztf', f'{i}.npz')): shutil.copy(f'ztf/{i}.npz', os.path.join(dry, 'ztf'))
    os.chdir(dry); import step2_test as T
    src = open(T.__file__, encoding='utf8').read(); body = textwrap.dedent(src.split("if __name__ == '__main__':\n", 1)[1]); ns = dict(vars(T)); ns['Pool'] = lambda n: multiprocessing.Pool(3); sys.argv = ['step2_test.py', name]; exec(compile(body, 'step2_test main', 'exec'), ns)
