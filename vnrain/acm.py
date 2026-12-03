"""DVB-S2 adaptive coding and modulation (ETSI EN 302 307-1 Table 13).

Owner: C.  MODCOD table: data/dvbs2_modcod.csv (28 rows).
For each Es/N0, choose the highest MODCOD with esn0_db + margin <= Es/N0;
throughput = Rs * spectral_efficiency.  Compare ACM with a fixed MODCOD (CCM).
"""


def best_modcod(esn0_db, margin_db=0.5):
    raise NotImplementedError("acm.best_modcod - C writes this")
