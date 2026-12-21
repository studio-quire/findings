"""Step 1's model inputs: one row per table star, from the archive's columns only, never its place on the sky (design-step1.md).
Run from runs/sky: `python inputs.py` writes inputs.parquet (32-bit floats, indexed by source_id). What each group is for:
  shape_*   the table's own model: depths, widths, separation, their errors, fit quality, readings inside eclipse
  freq_*    what other searches found, as a relation to the listed frequency: 1 same, 2 twice it, 0.5 half, 3, 1/3, 1.5, 0 something else
  coh_*     how well each band repeats at the searches' best frequency, and how the bands move together
  half_*    odd harmonics at half the dominant frequency: unequal minima, the mark of a period that should be doubled
  cls_*     Gaia's own classifiers (the earlier run that made the table, and the final one)
  fake_*    signals of the spacecraft's scan angle and of neighbours in the window
  near_*    crowding and blending
  star_*    brightness, colour, luminosity
  dr3_*     its entry in DR3's table, if it has one
Rowen (Claude Opus 5.5), 2026-12-20."""
import glob, sys
import numpy as np, pandas as pd, pyarrow.dataset as ds
SPAN = 1900.0
CLASSES = ['0GE', '1G', '1GE', '2G-A', '2G-B', '2G-C', '2G-D', '2G-X', '2G-Y', '2GE-A', '2GE-B', '2GE-Z']
BEST = ['ECL', 'ELL', 'SOLAR_LIKE', 'RR', 'DSCT|SXPHE', 'RS', 'YSO', 'CV', 'LPV', 'S', 'ACV', 'CP', 'WD', 'SDB', 'AGN', 'EP', 'HB']

def ratio(f, ref, tol=0.75 / SPAN):
    """Which simple multiple of the listed frequency another one is (0: none of them, nan: no other frequency)."""
    f, ref = np.asarray(f, float), np.asarray(ref, float); out = np.where(np.isfinite(f), 0.0, np.nan)
    for r in (1, 2, .5, 3, 1 / 3, 1.5, 4, .25, 2 / 3): out[(np.abs(f - r * ref) < tol) & (out == 0)] = r
    return out

def pieces(folder, part=''):
    """The downloaded pieces as one table."""
    fs = sorted(glob.glob(f'{folder}/{part}*.parquet')) or sorted(glob.glob(f'{folder}/*.csv')); return pd.concat([pd.read_parquet(f) if f.endswith('parquet') else pd.read_csv(f) for f in fs], ignore_index=True)

def build(T, G, A, B):
    """Inputs for the stars of T (the bulk table), with G (positions and magnitudes), A and B (the rest) on the same source_id."""
    X = {}; D = T.merge(G, on='source_id', how='left').merge(A, on='source_id', how='left').merge(B, on='source_id', how='left'); assert len(D) == len(T)
    f = D.frequency; lg = lambda v, lo=1e-12: np.log10(v.astype(float).clip(lower=lo)); sn = lambda v, e: v / e.where(e > 0); logit = lambda p: np.log10(p.clip(1e-7, 1 - 1e-7) / (1 - p.clip(1e-7, 1 - 1e-7)))
    X['period'] = -np.log10(f); X['cls'] = D.sample_classification.map({c: i for i, c in enumerate(CLASSES)}); X['n_obs'] = D.g_num_obs; X['g'] = D.g_median
    # the table's own model
    d1, d2, w1, w2 = D.derived_primary_ecl_depth, D.derived_secondary_ecl_depth, D.derived_primary_ecl_duration, D.derived_secondary_ecl_duration
    X['shape_rank'] = D.global_ranking; X['shape_chi2'] = lg(D.reduced_chi2); X['shape_sn'] = lg(D.g_signal_to_noise); X['shape_skew'] = D.g_skewness; X['shape_ferr'] = lg(D.frequency_error)
    X['shape_d1'] = lg(d1, 1e-4); X['shape_d2'] = lg(d2, 1e-4); X['shape_ratio'] = d2 / d1; X['shape_d1_sn'] = lg(sn(d1, D.derived_primary_ecl_depth_error), 1e-3); X['shape_d2_sn'] = lg(sn(d2, D.derived_secondary_ecl_depth_error), 1e-3)
    X['shape_diff_sn'] = (d1 - d2) / np.hypot(D.derived_primary_ecl_depth_error, D.derived_secondary_ecl_depth_error); X['shape_w1'] = w1; X['shape_w2'] = w2; X['shape_wdays'] = lg(w1 / f, 1e-5); s = (D.derived_secondary_ecl_phase - D.derived_primary_ecl_phase) % 1
    X['shape_sep'] = np.minimum(s, 1 - s); X['shape_in1'] = w1 * D.g_num_obs; X['shape_in2'] = w2 * D.g_num_obs; X['shape_cos'] = lg(D.geom_model_cosine_half_period_amplitude, 1e-4); X['shape_cos_sn'] = sn(D.geom_model_cosine_half_period_amplitude, D.geom_model_cosine_half_period_amplitude_error)
    X['shape_s1'] = D.geom_model_gaussian1_sigma; X['shape_s2'] = D.geom_model_gaussian2_sigma; X['shape_s1_sn'] = lg(sn(D.geom_model_gaussian1_sigma, D.geom_model_gaussian1_sigma_error), 1e-3); X['shape_s2_sn'] = lg(sn(D.geom_model_gaussian2_sigma, D.geom_model_gaussian2_sigma_error), 1e-3)
    X['shape_bp'] = D.delta_global_ranking_bp_min_g; X['shape_rp'] = D.delta_global_ranking_rp_min_g; X['shape_rv'] = D.frequency_rv_consistency_flag
    # what other searches found
    for k, c in dict(ls='ls_frequency', hyb='hybrid_frequency', mod='model_frequency', scan='phot_g_freq', short='short_freq', astro='astro_circ_freq', dr3='dr3_frequency').items(): X['freq_' + k] = ratio(D[c], f)
    rot = 1 / D.best_rotation_period.astype(float); X['freq_rot'] = ratio(rot, f); X['freq_agree'] = sum(np.isin(X['freq_' + k], [1, 2]).astype(int) for k in ('ls', 'hyb', 'scan', 'short'))
    X['coh_fap'] = D.ls_frequency_fap_log10_g_fov; X['coh_sde'] = D.ls_frequency_sde_g_fov; X['coh_scan_fap'] = D.phot_g_freq_fap; X['coh_scan_sde'] = D.phot_g_freq_sde; X['coh_scan_ampl'] = D.phot_g_freq_ampl
    for p in ('ls', 'hybrid'):
        for b in ('g_fov', 'bp', 'rp'): X[f'coh_{p}_pow_{b}'] = D[f'{p}_frequency_ls_power_{b}']; X[f'coh_{p}_lk_{b}'] = D[f'{p}_frequency_lk_statistic_{b}']
    for c in ('abbe_folded_mag_g_fov', 'spearman_g_bp', 'spearman_g_rp', 'spearman_bp_rp', 'correlation_metric_r', 'abbe_mag_g_fov', 'skewness_mag_g_fov', 'kurtosis_mag_g_fov', 'gvd_probability'): X['coh_' + c] = D[c]
    for c in ('stetson_mag_g_fov', 'stetson_mag_bp_rp', 'stetson_mag_g_bp', 'stetson_mag_g_rp', 'std_dev_over_rms_err_mag_bp', 'std_dev_over_rms_err_mag_rp', 'std_dev_over_rms_err_mag_g_fov'): X['coh_' + c] = np.arcsinh(D[c].astype(float))
    X['coh_rng_bp'] = D.trimmed_range_mag_bp / D.trimmed_range_mag_g_fov; X['coh_rng_rp'] = D.trimmed_range_mag_rp / D.trimmed_range_mag_g_fov; X['coh_rng_bprp'] = D.trimmed_range_mag_bp / D.trimmed_range_mag_rp; X['coh_short_abbe'] = D.short_abbe; X['coh_abbe_ccd'] = D.abbe_mag_gccd
    # Fourier shapes at the dominant frequency and at half of it
    for h in ('', '_half'):
        a = {k: D[f'model{h}_a{k}_g_fov'] for k in (1, 2, 3)}; e = {k: D[f'model{h}_a{k}_error_g_fov'] for k in (1, 2, 3)}; n = 'half' if h else 'four'
        for k in (1, 2, 3): X[f'{n}_a{k}_sn'] = lg(sn(a[k], e[k]), 1e-2)
        X[n + '_a1'] = lg(a[1], 1e-4); X[n + '_r21'] = lg(D[f'model{h}_r21_g_fov'], 1e-3); X[n + '_phi21'] = D[f'model{h}_phi21_g_fov']; X[n + '_r31'] = lg(D[f'model{h}_r31_g_fov'], 1e-3)
    # Gaia's classifiers
    X['cls_score'] = logit(D.classification_score.astype(float)); X['cls_best'] = D.best_class.map({c: i for i, c in enumerate(BEST)}).fillna(len(BEST)); X['cls_best_prob'] = logit(D.best_prob.astype(float))
    for c in 'ecl ell ew ea_eb solarlike rr dsct_sxphe rs yso cv lpv acv s other'.split(): X['cls_p_' + c] = logit(D['prob_' + c].astype(float))
    for c in ('rotation_modulation', 'short_timescale', 'rrlyrae', 'compact_companion', 'long_period_variable', 'yso'): X['cls_in_' + c] = D['in_vari_' + c].astype(str).str.lower().map({'true': 1.0, 'false': 0.0, '1': 1.0, '0': 0.0})
    # signals of the spacecraft and of neighbours
    for c in ('phot_g_corr_ipd', 'phot_g_corr_exf', 'phot_g_scanangle_sig2', 'phot_g_scanangle_sig4', 'phot_g_scanangle_sig24', 'phot_g_scanangle_f2', 'astro_scanangle_sig35', 'astro_circ_freq_fap', 'spearman_g_ipd'): X['fake_' + c] = D[c]
    X['fake_ampl24'] = D.phot_g_scanangle_ampl24 / D.trimmed_range_mag_g_fov; X['fake_harm_g'] = D.phot_g_harmonic_amplitude; X['fake_harm_bp'] = D.phot_bp_harmonic_amplitude; X['fake_harm_rp'] = D.phot_rp_harmonic_amplitude; X['fake_scan_chi2'] = lg(D.phot_g_scanangle_red_chi2)
    n = D.phot_bp_n_obs.where(D.phot_bp_n_obs > 0); X['near_density'] = lg(D.source_density_r100_arcsec, 1e-4); X['near_blend'] = D.phot_bp_n_blended_transits / n; X['near_contam'] = D.phot_bp_n_contaminated_transits / n; X['near_blend_rp'] = D.phot_rp_n_blended_transits / n
    for c in ('ipd_frac_multi_peak', 'ipd_frac_odd_win', 'ipd_frac_high_gof', 'ipd_gof_harmonic_amplitude', 'ruwe', 'astrometric_gof_al', 'num_noisy_ccd'): X['near_' + c] = D[c]
    X['near_excess_noise'] = lg(D.astrometric_excess_noise, 1e-3)
    # the star
    col = D.phot_bp_mean_mag - D.phot_rp_mean_mag; X['star_colour'] = col; X['star_g_rp'] = D.phot_g_mean_mag - D.phot_rp_mean_mag; X['star_redder'] = col - D.median_bp_minus_rp_r100_arcsec; plx = D.parallax / D.parallax_error; X['star_plx_sn'] = plx
    X['star_mg'] = (D.phot_g_mean_mag + 5 * np.log10((D.parallax / 100).where(plx > 5))); X['star_pm'] = lg(np.hypot(D.pmra, D.pmdec), 1e-2); X['star_flux_bp'] = lg(D.phot_bp_mean_flux_over_error, 1e-1); X['star_flux_rp'] = lg(D.phot_rp_mean_flux_over_error, 1e-1)
    X['dr3_listed'] = D.dr3_frequency.notna().astype(float); X['dr3_rank'] = D.dr3_ranking; X['dr3_dmag'] = D.dr3_dmag
    return pd.DataFrame({k: np.asarray(v, dtype=np.float32) for k, v in X.items()}, index=pd.Index(D.source_id.values, name='source_id'))

if __name__ == '__main__':
    T = ds.dataset('eb/data', format='parquet').to_table().to_pandas().drop(columns='solution_id').sort_values('source_id').reset_index(drop=True); out = []      # by the archive's pieces of 40,000, so that memory stays small
    for k, a in enumerate(range(0, len(T), 40000)):
        t = T.iloc[a:a + 40000]; G = pd.read_csv(f'eb_gaia/{k:03d}.csv').drop(columns=['ra', 'dec']); A = pd.read_parquet(f'eb_more/A{k:03d}.parquet'); B = pd.read_parquet(f'eb_more/B{k:03d}.parquet').drop(columns=['l', 'b', 'ecl_lat'])
        assert len(G) == len(A) == len(B) == len(t); out.append(build(t, G, A, B))
    X = pd.concat(out); assert X.index.is_unique and len(X) == len(T); X.to_parquet('inputs.parquet'); print(X.shape, round(X.memory_usage().sum() / 1e9, 2), 'GB; share filled, the emptiest:', X.notna().mean().sort_values().head(15).round(2).to_dict())
