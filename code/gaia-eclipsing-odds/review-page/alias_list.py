"""Referee: the alias list as published, against the table. Run from the repo root."""
import pandas as pd, numpy as np
A = pd.read_csv('runs/sky/deposit/ogle-daily-aliases.csv'); t = pd.read_parquet('runs/sky/deposit/gaia-dr4-eclipsing-odds.parquet'); B = pd.read_csv('findings/code/gaia-eclipsing-odds/data/ogle-daily-aliases.csv')
print('bundle copy equals deposit copy:', A.equals(B)); print('catalogue prefix:', A.ogle_id.str.extract(r'OGLE-(\w+)-')[0].value_counts().to_dict())
m = A.merge(t, on='source_id', how='left'); print('all in table and marked alias:', (m.ogle_relation == 'alias').all(), '; table aliases', (t.ogle_relation == 'alias').sum(), '; ids agree', (m.ogle_id_x == m.ogle_id_y).all(), '; periods agree', np.allclose(m.gaia_period, m.period, rtol=1e-6), np.allclose(m.ogle_period_x, m.ogle_period_y, rtol=1e-6))
print('sky of the aliases:', m.sky.value_counts().to_dict(), '; in_dr3', m.in_dr3.mean().round(3))
print('table odds of the aliases: mean p_right', m.p_right.mean().round(3), 'p_half', m.p_half.mean().round(3), 'p_other', m.p_other.mean().round(3), '; p_right < 0.5 in', (m.p_right < .5).sum(), '; p_other > 0.5 in', (m.p_other > .5).sum())
g = A[A.verdict == 'gaia']; print('\nverdict gaia:', len(g), '; explained at Gaia period: under 0.3:', (g.explained_at_gaia_period < .3).sum(), ', 0.3-0.5:', g.explained_at_gaia_period.between(.3, .5).sum(), ', 0.5-0.7:', g.explained_at_gaia_period.between(.5, .7, inclusive='right').sum(), ', over 0.7:', (g.explained_at_gaia_period > .7).sum())
print('smallest margins among "gaia":'); print(g.assign(margin=g.explained_at_gaia_period - g.explained_at_ogle_period).nsmallest(12, 'margin')[['ogle_id', 'gaia_class', 'G', 'gaia_readings', 'gaia_period', 'ogle_period', 'explained_at_gaia_period', 'explained_at_ogle_period', 'margin']].to_string(index=False))
print('\nmedian', A.explained_at_gaia_period.median(), A.explained_at_ogle_period.median(), '; explained at OGLE period over 0.3:', (A.explained_at_ogle_period > .3).sum())
print('readings', A.gaia_readings.describe().round(0).to_dict()); print('G', A.G.describe().round(2).to_dict())
# is OGLE's period ever the longer, eclipsing-type, many-day one?
print('OGLE period over 5 d:', (A.ogle_period > 5).sum(), '; Gaia over 5 d:', (A.gaia_period > 5).sum())
print('Gaia period within 1% of 1, 1/2, 1/3, 1/4 d:', sum((abs(A.gaia_period * k - 1) < .01).sum() for k in (1, 2, 3, 4)), '; OGLE:', sum((abs(A.ogle_period * k - 1) < .01).sum() for k in (1, 2, 3, 4)))
