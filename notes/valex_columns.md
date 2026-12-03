# ValEx Rev8.3.0 - column map (data/raw/CG-3M3J-13-ValEx-Rev8.3.0.xlsx)

## Sheet "P.618-14 A_Rain"  (header rows 21-22, data from row 23, 64 rows)
Inputs : C lat (°N) | D lon (°E) | E sat lon | F hs (km) | G f (GHz) | H elevation θ (°) | I tau (°) | J p (%)
         K hR (km) | L R0.01 (mm/h)        <- feed these directly into p618_rain.rain_attenuation
Intermediate: M Ls (km) | N LG (km) | O γR (dB/km) | P r0.01 | Q ν0.01 | R LE (km) | S A0.01 (dB) | T beta
Result : U Ap (dB)

## Sheet "P.838-3 Sp.Att"  (data from row 20, 64 rows)
Inputs : F elevation θ (°) | G f (GHz) | H R0.01 (mm/h) | I tau (°)
Results: J kH | K kV | L αH | M αV | N k | O α | P γR (dB/km)

## Notes
- Frequencies tested: 14.25 and 29 GHz; p = 0.001, 0.01, 0.1, 1 %; tau = 0° or 90°
- Latitudes 3.1°N to 51.5°N, elevations 20° to 86° -> both beta branches are exercised
- No p = 0.5 % rows -> 99.5 % availability cannot be checked against ITU values
- Rain rates in this file come from P.837-7, not P.837-8
