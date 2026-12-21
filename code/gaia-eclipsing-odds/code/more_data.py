"""Download the rest of what step 1 uses; resumable. Run from runs/sky as a share job. It starts on the archive when
flag_data.py has finished, so that one big query of ours runs there at a time.
1. OGLE's other variable stars in the bulge and disk (a Gaia candidate among them is a variable of another kind), and its
   binaries in the Magellanic Clouds (a transfer test: other stars, other crowding, other scanning).
2. For every star in Gaia DR4's eclipsing binary table, what else the archive says about it: the final classifier (the table
   was made with an earlier one), the period searches made for the classifier and for the scan-angle check, how G, BP and RP
   vary together, scan-angle signals, blending, source density, and the star's entry in DR3's table of eclipsing binaries.
   Each piece is kept as parquet (32-bit floats) once it holds every star of its range.
Rowen (Claude Opus 5.5), 2026-12-20."""
import io, os, re, sys, time
import numpy as np, pandas as pd, pyarrow.parquet as pq
from flag_data import OGLE, STEP, TAP, call, patient, save

OTHER = {'blg/rot': 'ident.dat rot.dat', 'blg/lpv': 'ident.dat Miras.dat', 'blg/dsct': 'ident.dat dsct.dat', 'blg/rrlyr': 'ident.dat RRab.dat RRc.dat', 'blg/cep': 'ident.dat', 'blg/t2cep': 'ident.dat',
         'blg/hb': 'ident.dat hb.dat', 'blg/transits': 'ident.dat', 'blg/dpv': 'DPV.dat', 'gd/lpv': 'ident.dat Miras.dat', 'gd/dsct': 'ident.dat dsct.dat', 'gd/rrlyr': 'ident.dat RRab.dat RRc.dat',
         'gd/cep': 'ident.dat', 'gd/t2cep': 'ident.dat', 'BLAP': 'blap.dat', 'lmc/ecl': 'ident.dat ecl.dat ell.dat', 'smc/ecl': 'ident.dat ecl.dat ell.dat'}

# alias: (table, join condition, columns; "a=b" keeps column a under the name b)
JOINS = {
 'A': {
  's': ('gaiadr4.spurious_signal', 's.source_id = e.source_id', 'phot_g_freq phot_g_freq_ampl phot_g_freq_fap phot_g_freq_sde phot_g_n_obs_excl_epsl phot_g_corr_ipd phot_g_corr_exf phot_g_scanangle_sig2 phot_g_scanangle_sig4 '
        'phot_g_scanangle_sig24 phot_g_scanangle_ampl24 phot_g_scanangle_ampl24_over_error phot_g_scanangle_red_chi2 phot_g_scanangle_f2 astro_scanangle_sig35 astro_circ_freq astro_circ_freq_fap astro_circ_scanangle_freq_fap'),
  't': ('gaiadr4.vari_short_timescale', 't.source_id = e.source_id', 'frequency=short_freq mean_of_fov_abbe_values=short_abbe amplitude_estimate=short_ampl number_of_fov_transits=short_n'),
  'c': ('gaiadr4.vari_classifier_result', "c.source_id = e.source_id AND c.classifier_name = 'Ovr'", 'classifier_best_class_name=best_class classifier_best_class_prob=best_prob used_in_training '
        + ' '.join('prob_' + x for x in 'ecl ell ew ea_eb solarlike rr dsct_sxphe rs yso cv lpv acv cp s sdb wd agn gdor spb hb ep other'.split())),
  'f': ('gaiadr4.vari_classifier_feature', 'f.source_id = e.source_id', 'source_density_r100_arcsec median_bp_minus_rp_r100_arcsec median_bp_minus_g_fov_r100_arcsec model_frequency '
        + ' '.join(f'{p}_frequency{q}' for p in ('ls', 'hybrid') for q in ('', *(f'_{m}_{b}' for m in ('ls_power', 'lk_statistic') for b in ('g_fov', 'bp', 'rp')))) + ' ls_frequency_sde_g_fov ls_frequency_fap_log10_g_fov '
        + ' '.join(f'model{h}_{k}_g_fov' for h in ('', '_half') for k in 'a1 a1_error a2 a2_error a3 a3_error r21 phi21 r31 phi31'.split())),
  'g': ('gaiadr4.vari_gvd_classifier_feature', 'g.source_id = e.source_id', 'gvd_probability abbe_folded_mag_g_fov abbe_mag_g_fov_left_pval iqr_mag_g_fov_pval kurtosis_mag_g_fov_left_pval kurtosis_mag_g_fov_right_pval '
        'log_range_mag_g_fov log_std_dev_mag_g_ccd log_std_dev_mag_g_fov outlier_median_g_fov_pval pearson_bp_rp spearman_bp_rp_pval spearman_g_ipd std_dev_mag_bp_over_rp stetson_mag_bp_rp_pval stetson_mag_g_fov_pval '
        'skewness_mag_g_fov_left_pval skewness_mag_g_fov_right_pval'),
 },
 'B': {
  'v': ('gaiadr4.vari_summary', 'v.source_id = e.source_id', 'skewness_mag_g_fov kurtosis_mag_g_fov num_selected_g_fov num_selected_bp num_selected_rp time_duration_g_fov abbe_mag_g_fov abbe_mag_gccd outlier_median_g_fov stetson_mag_g_fov '
        'stetson_mag_bp_rp stetson_mag_g_bp stetson_mag_g_rp spearman_g_bp spearman_g_rp spearman_bp_rp trimmed_range_mag_g_fov trimmed_range_mag_bp trimmed_range_mag_rp iqr_mag_g_fov '
        + ' '.join('std_dev_over_rms_err_mag_' + b for b in ('g_fov', 'bp', 'rp')) + ' ' + ' '.join('in_vari_' + x for x in 'rotation_modulation short_timescale rrlyrae cepheid long_period_variable compact_companion yso agn pms_oscillator planetary_transit flaring_star'.split())),
  'p': ('gaiadr4.all_source_photometry', 'p.source_id = e.source_id', 'phot_g_mean_flux_over_error phot_bp_mean_flux_over_error phot_rp_mean_flux_over_error phot_bp_n_obs phot_bp_n_blended_transits phot_bp_n_contaminated_transits phot_rp_n_blended_transits '
        'phot_rp_n_contaminated_transits phot_g_harmonic_amplitude phot_bp_harmonic_amplitude phot_rp_harmonic_amplitude num_noisy_ccd correlation_metric_r correlation_metric_diag_dist col_const_prob unreliable_g unreliable_bp unreliable_rp'),
  'h': ('gaiadr4.gaia_source', 'h.source_id = e.source_id', 'l b ecl_lat ipd_frac_odd_win ipd_frac_high_gof ipd_gof_harmonic_amplitude astrometric_excess_noise astrometric_gof_al visibility_periods_used phot_variable_best_class phot_variable_score blended'),
  'm': ('gaiadr4.vari_rotation_modulation', 'm.source_id = e.source_id', 'best_rotation_period'),
  'n': ('gaiadr4.dr3_neighbourhood', "n.source_id = e.source_id AND n.probable_match = 'true'", 'dr3_source_id angular_distance=dr3_distance magnitude_difference=dr3_dmag'),
  'o': ('gaiadr3.vari_eclipsing_binary', 'o.source_id = n.dr3_source_id', 'frequency=dr3_frequency global_ranking=dr3_ranking model_type=dr3_model'),
 }}

GROUPS = {'A': ['s', 't', 'c', 'f', 'g'], 'B': ['v', 'p', 'h', 'm', 'n+o']}     # one query each; o joins on n's column

def query(part, lo, hi, group=None):
    """The table's stars from lo to hi and the columns of the joined tables named in group (all of the part's if None)."""
    J = {a: JOINS[part][a] for a in (group.split('+') if group else JOINS[part])}
    cols = [f'{a}.{c.replace("=", " AS ")}' for a, (_, _, cs) in J.items() for c in cs.split()]
    joins = ' '.join(f'LEFT JOIN {t} AS {a} ON ({on})' for a, (t, on, _) in J.items())
    return f'SELECT e.source_id, {", ".join(cols)} FROM gaiadr4.vari_eclipsing_binary AS e {joins} WHERE e.source_id BETWEEN {lo} AND {hi}'

class TooSlow(Exception): pass

def message(err):
    """The archive's reason for a failed job: a UWS errorSummary or a VOTable with QUERY_STATUS ERROR (both seen 12-20)."""
    short = lambda s: s if len(s) < 500 else s[:120] + ' [...] ' + s[-360:]      # the reason comes after the query's text
    for pat in (r'<uws:message>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</uws:message>', r'<INFO name="QUERY_STATUS" value="ERROR">(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</INFO>'):
        m = re.search(pat, err, re.S)
        if m: return short(' '.join(m.group(1).split()))
    return short(' '.join(re.sub(r'<[^>]+>', ' ', err).split()))

def run(q):
    """One asynchronous job; the csv text of its result, downloaded at 4 MB/s at most. Since DR4 the archive stops an
    anonymous job after 60 s of execution (12-20: 'Maximum execution time (60 s) reached. Job aborted.', or 'canceling statement
    due to user request' after ~54 s in the database): TooSlow."""
    r = call(TAP, dict(REQUEST='doQuery', LANG='ADQL', FORMAT='csv', PHASE='RUN', QUERY=q)); url = r.geturl().rstrip('/'); body = r.read().decode('utf8', 'replace')
    if not re.search(r'/async/[\w-]+$', url): url = TAP + '/' + re.search(r'<(?:uws:)?jobId>(?:<!\[CDATA\[)?([\w-]+)', body).group(1)
    t = time.time()
    while (phase := call(url + '/phase', timeout=60).read().decode().strip()) in ('QUEUED', 'EXECUTING', 'PENDING', 'RUN'):
        if time.time() - t > 5400: raise TimeoutError('90 minutes in ' + phase)
        time.sleep(5)
    if phase != 'COMPLETED':
        msg = message(call(url + '/error', timeout=60).read().decode('utf8', 'replace'))
        if 'Maximum execution time' in msg or 'canceling statement due to user request' in msg: raise TooSlow(msg)      # the second: the same limit, met inside the database (n+o, 12-20)
        raise RuntimeError(phase + ': ' + msg)
    t = time.time(); out = []; n = 0
    with call(url + '/results/result') as r:
        while b := r.read(1 << 20): out.append(b); n += len(b); time.sleep(max(0, n / 4e6 - (time.time() - t)))
    return b''.join(out)

SIZE, GOOD, KEPT = {}, {}, {}       # stars per query by group (halved past 60 s, doubled after twelve good ones); groups fetched, by piece

def fetch(part, group, ids):
    """One group's rows for these stars (a contiguous run of the sorted table). Each joined table costs the archive about the
    same whatever the number of stars (12-20: vari_summary 17-46 s for 1,000 or 10,000), so a query holds as many as it can."""
    out, a, slow, bad = [], 0, 0, 0; g = part + group
    while a < len(ids):
        k = min(SIZE.setdefault(g, 40000), len(ids) - a); sub = ids[a:a + k]
        try: d = pd.read_csv(io.BytesIO(run(query(part, sub[0], sub[-1], group))), dtype={'dr3_source_id': 'Int64'}, low_memory=False)
        except TooSlow:
            slow += 1
            if k > 5000: SIZE[g] = max(5000, k // 2); GOOD[g] = 0; print(time.strftime('%H:%M'), f'{g}: past 60 s at {k} stars; {SIZE[g]} a query now', flush=True); time.sleep(3); continue
            if slow > 6: raise RuntimeError(f'{g}: {k} stars still run past 60 s')
            print(time.strftime('%H:%M'), f'{g}: past 60 s at {k} stars; again in a minute', flush=True); time.sleep(60); continue
        except RuntimeError as e:
            bad += 1
            if bad > 4: raise
            print(time.strftime('%H:%M'), f'{g}: {e}; again in {30 * 2 ** bad} s', flush=True); time.sleep(30 * 2 ** bad); continue
        if len(d) >= 50000: raise RuntimeError('the result may be cut at 50000 rows')
        out.append(d); a += k; GOOD[g] = GOOD.get(g, 0) + 1
        if GOOD[g] >= 12 and SIZE[g] < 40000: SIZE[g] = min(40000, 2 * SIZE[g]); GOOD[g] = 0
        time.sleep(2)
    d = pd.concat(out, ignore_index=True)
    if 'dr3_distance' in d: d = d.sort_values('dr3_distance')
    d = d.drop_duplicates('source_id').sort_values('source_id').reset_index(drop=True); assert np.array_equal(d.source_id.to_numpy(), ids), (group, len(d), len(ids)); return d

def piece(part, ids, path):
    """Every group of the part for these stars, side by side in the order of JOINS (as one joined query gave them before)."""
    ds_ = []
    for group in GROUPS[part]:
        key = (path, group)
        if key not in KEPT: KEPT[key] = fetch(part, group, ids)
        ds_.append(KEPT[key] if not ds_ else KEPT[key].drop(columns='source_id'))
    d = pd.concat(ds_, axis=1); n = len(d)
    for c in d.columns:
        if d[c].dtype == np.float64 and not c.endswith('frequency') and c not in ('phot_g_freq', 'short_freq', 'astro_circ_freq'): d[c] = d[c].astype(np.float32)
    d.to_parquet(path + '.tmp', index=False); os.replace(path + '.tmp', path)
    for group in GROUPS[part]: KEPT.pop((path, group), None)
    return n

if __name__ == '__main__':
    os.makedirs('ogle_other', exist_ok=True)
    for d, fs in OTHER.items():
        for f in ['README', *fs.split()]: save(f'{OGLE}{d}/{f}', f'ogle_other/{d.replace("/", "-")}-{f}')
    ids = np.sort(pq.read_table('eb_core.parquet', columns=['source_id'])['source_id'].to_numpy()); K = range(0, len(ids), STEP)
    while any(not os.path.exists(f'eb_gaia/{k // STEP:03d}.csv') for k in K): time.sleep(60)
    os.makedirs('eb_more', exist_ok=True)
    for part in sorted(JOINS):
        for k in K:
            path = f'eb_more/{part}{k // STEP:03d}.parquet'
            if os.path.exists(path): continue
            t = time.time(); n = patient(lambda: piece(part, ids[k:k + STEP], path), path)
            if k // STEP % 5 == 0: print(time.strftime('%H:%M'), path, n, 'rows', round(time.time() - t), 's', round(os.path.getsize(path) / 1e6, 1), 'MB', flush=True)
            time.sleep(3)
    print('all done:', len(os.listdir('eb_more')), 'pieces', flush=True)
