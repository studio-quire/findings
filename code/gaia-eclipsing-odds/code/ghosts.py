"""Table stars that may show a neighbour's eclipses: another table star within 5 arcsec whose period is the same, half or twice (to a quarter
cycle over Gaia's span). Of such a pair the one with the deeper dips is the likelier source; the other is the ghost. Writes ghosts.parquet:
source_id, the neighbour, its distance, the relation of periods, whether this is the shallower one. No label is used.
Run from runs/sky. Rowen (Claude Opus 5.5), 2026-12-21."""
import numpy as np, pandas as pd, pyarrow.dataset as ds
from scipy.spatial import cKDTree
from truth26 import gaia, relation, unit, arcsec
G = gaia(); G = G[G.ra.notna()].reset_index(drop=True); x = unit(G.ra, G.dec); p = cKDTree(x).query_pairs(np.radians(5 / 3600), output_type='ndarray'); d = arcsec(np.linalg.norm(x[p[:, 0]] - x[p[:, 1]], axis=1)); P = 1 / G.frequency.to_numpy(); r = relation(P[p[:, 0]], P[p[:, 1]]); rng = np.random.default_rng(0); q = p[:, 1].copy(); rng.shuffle(q); chance = np.isin(relation(P[p[:, 0]], P[q]), ['1/1', '1/2', '2/1']).mean()
rel = np.isin(r, ['1/1', '1/2', '2/1']); print(len(G), 'stars;', len(p), 'pairs within 5 arcsec; related periods', int(rel.sum()), f'({rel.mean():.3f}; by chance {chance:.5f})')
b = pd.cut(d, [0, .3, .6, 1, 1.5, 2, 3, 4, 5]); print(pd.DataFrame(dict(b=b, rel=rel)).groupby('b', observed=True).rel.agg(['size', 'sum', 'mean']).round(3).to_string())
depth = np.nan_to_num(G.derived_primary_ecl_depth.to_numpy(float)); out = []
for i, j in ((0, 1), (1, 0)): out.append(pd.DataFrame(dict(source_id=G.source_id.to_numpy()[p[rel, i]], neighbour=G.source_id.to_numpy()[p[rel, j]], sep=d[rel], rel=relation(P[p[rel, i]], P[p[rel, j]]), shallower=depth[p[rel, i]] < depth[p[rel, j]])))
O = pd.concat(out).sort_values('sep').drop_duplicates('source_id'); O.to_parquet('ghosts.parquet', index=False); print(len(O), 'stars have such a neighbour;', int(O.shallower.sum()), 'are the shallower of the two')
