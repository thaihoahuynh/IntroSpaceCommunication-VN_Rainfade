"""Clear-sky downlink budget and rain-degraded Es/N0 (Lecture 10, P.618-14 sec. 3).

Owner: C.
    C/N0 = EIRP - FSPL - L_other + G/T + 228.6          (dB-Hz)
    Es/N0 = C/N0 - 10 log10(Rs)
    Rain: Es/N0(p) = Es/N0_clear - Ap - dNoise(p),
          T_sky = T_mr (1 - 10^(-Ap/10)),  dNoise = 10 log10((T_sys + T_sky)/T_sys)
"""


def esn0_clear_sky(params, slant_range_km):
    raise NotImplementedError("linkbudget.esn0_clear_sky - C writes this")
