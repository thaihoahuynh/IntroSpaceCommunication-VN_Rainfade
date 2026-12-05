"""DVB-S2 adaptive coding and modulation (ETSI EN 302 307-1 V1.4.1, Table 13).

Owner: C.
- MODCOD table: data/dvbs2_modcod.csv (28 rows: ideal Es/N0 and spectral efficiency).
- ACM: at every moment use the most efficient MODCOD whose Es/N0 + margin <= current C/N.
- CCM: one fixed MODCOD, chosen so that the link works for a target availability.
- Annual statistics: the rain attenuation A(p) is exceeded for p % of the year (ITU-R P.618-14),
  so C/N(p) and the throughput are known as a function of the time percentage p.
"""
import numpy as np

from vnrain.io import read_csv

MODCODS = read_csv("dvbs2_modcod.csv").sort_values("esn0_db").reset_index(drop=True)


def best_modcod(cn_db, margin_db=0.5):
    """Index (row of MODCODS) of the best MODCOD that works at C/N, or -1 if even QPSK 1/4 fails."""
    cn = np.atleast_1d(np.asarray(cn_db, dtype=float))
    ok = MODCODS["esn0_db"].values[None, :] + margin_db <= cn[:, None]       # usable MODCODs
    eff = np.where(ok, MODCODS["spectral_efficiency"].values[None, :], -1.0)
    idx = eff.argmax(axis=1)
    idx = np.where(ok.any(axis=1), idx, -1)
    return idx if np.ndim(cn_db) else int(idx[0])


def modcod_name(idx):
    return "outage" if idx < 0 else MODCODS.loc[idx, "modcod"]


def throughput_mbps(idx, rs_mbaud):
    """Gross throughput (Mbit/s) = symbol rate x spectral efficiency; 0 in outage."""
    eff = np.where(np.asarray(idx) >= 0, MODCODS["spectral_efficiency"].values[np.maximum(idx, 0)], 0.0)
    return rs_mbaud * eff


def annual_statistics(p_pct, cn_db, rs_mbaud, margin_db=0.5, ccm_availability=99.9):
    """ACM vs CCM over an average year.

    p_pct  : increasing time percentages (e.g. 0.001 ... 5 %)
    cn_db  : C/N exceeded-below for p % of the time, i.e. C/N(p) = C/N_clear - A(p) - noise rise
    Each interval between two grid points gets the throughput of its worse end (conservative);
    the rest of the year (above the largest p) gets the throughput at the largest p.
    Returns a dict with mean throughputs, outage and the time share of each MODCOD.
    """
    p = np.asarray(p_pct, dtype=float)
    idx = best_modcod(cn_db, margin_db)
    thr = throughput_mbps(idx, rs_mbaud)
    # time fraction (%) of each interval: [0, p0], [p0, p1], ..., [p_last, 100]
    widths = np.diff(np.concatenate([[0.0], p, [100.0]]))
    thr_int = np.concatenate([thr, [thr[-1]]])           # worse end of each interval
    idx_int = np.concatenate([idx, [idx[-1]]])
    acm_mean = np.sum(widths * thr_int) / 100.0
    outage_pct = np.sum(widths[idx_int < 0])
    share = {}
    for i, w in zip(idx_int, widths):
        share[modcod_name(i)] = share.get(modcod_name(i), 0.0) + w
    # CCM: the best MODCOD that still works at p = 100 - availability
    p_target = 100.0 - ccm_availability
    cn_target = np.interp(p_target, p, cn_db)
    ccm_idx = best_modcod(cn_target, margin_db)
    ccm_thr = float(throughput_mbps(ccm_idx, rs_mbaud))
    ccm_mean = ccm_thr * ccm_availability / 100.0
    return dict(acm_mean_mbps=acm_mean, acm_outage_pct=outage_pct,
                ccm_modcod=modcod_name(ccm_idx), ccm_mean_mbps=ccm_mean,
                acm_gain_pct=100.0 * (acm_mean / ccm_mean - 1) if ccm_mean > 0 else np.inf,
                clear_modcod=modcod_name(idx[-1]), time_share_pct=share)
