# Rain Attenuation and Link Availability across Vietnam

PH035IU Introduction to Space Communications - Group Project 2 (Fall 2026)

**Question:** How much rain-fade margin do earth stations across Vietnam need to reach
99.5 %, 99.9 % and 99.99 % availability towards a satellite at 132°E, at C, Ku and
(hypothetical) Ka band?

- Scenario 1 (real): VINASAT-1 at 132°E, C and Ku band.
- Scenario 2 (hypothetical): a Ka-band payload co-located at 132°E.

## How to reproduce

```
pip install -r requirements.txt
python scripts/fetch_data.py      # downloads every source file into data/raw/
python run_all.py                 # writes every table and figure into outputs/
python -m pytest                  # 26 tests
```

Large files (the ITU-R P.837-8 map ZIP, ~360 MB) are not stored in this repository.
`fetch_data.py` downloads them again; `data/provenance.csv` records the URL, UTC download
time and SHA-256 checksum of every file so the copy can be verified.
The first `run_all.py` run reads the maps from the ZIP files and caches them in `data/maps/`.

## Repository layout

| Path | Content |
|---|---|
| `data/sources.csv` | List of files to download (name, URL, note) |
| `data/provenance.csv` | Written by the script: URL, date, SHA-256, size, who downloaded |
| `data/raw/` | Downloaded files - never edited by hand |
| `data/sites.csv` | Earth-station sites: latitude, longitude, height and its source |
| `data/nso_rainfall_annual.csv` | Annual rainfall 2019-2025, NSO Statistical Yearbook 2025, Tables 4 & 6 |
| `data/nso_rainfall_monthly_2025.csv` | Monthly rainfall 2025, NSO Statistical Yearbook 2025, Table 5 |
| `data/p838_*.csv` | ITU-R P.838-3 coefficients (Tables 1-5) |
| `data/dvbs2_modcod.csv` | DVB-S2 MODCOD thresholds, ETSI EN 302 307-1 Table 13 |
| `data/link_params.csv` | Downlink parameters for C, Ku and Ka band |
| `data/geo/` | Base map for Fig. 1.1 and 5.3: Natural Earth (public domain) 63 provinces of Viet Nam before the 2025 merger, and neighbouring countries |
| `vnrain/` | Python package: `basemap`, `geometry`, `maps`, `p838`, `p618_rain`, `roddy`, `linkbudget`, `acm`, `validate` |
| `tests/` | Automatic tests (ITU-R ValEx, P.838-3 Table 5, Lecture 3/4/10 examples) |
| `scripts/fetch_data.py` | Download + provenance script |
| `run_all.py` | Produces all tables and figures of the report |
| `outputs/tables/`, `outputs/figures/` | Results |
| `notes/` | Working notes (ValEx column map) |
| `Paper-to-read/` | Reference PDFs kept for reading (ITU-R P.618-14, P.838-3) |

## Figures and tables in the report

| Report item | File | Produced by |
|---|---|---|
| Figure 1.1 | `outputs/figures/fig1_1_sites.png` | `run_all.py` |
| Figure 5.1, Table 5.2 | `fig5_1_ours_vs_itur.png`, `validation_itur*.csv` | `vnrain/validate.py` |
| Table 5.3 | `validation_lecture_example.csv` | `vnrain/roddy.py` |
| Table 5.4 | `look_angles.csv` | `vnrain/geometry.py` |
| Table 3.3 | `rain_inputs.csv` | `vnrain/maps.py` |
| Table 5.5, Figure 5.2 | `fade_margins.csv`, `fig5_2_attenuation_vs_p.png` | `vnrain/p618_rain.py` |
| Figure 5.3 | `fig5_3_ka_margin_map.png` | `run_all.py` |
| Table 5.6, Figure 5.4 | `validation_nso.csv`, `fig5_4_rainfall_itu_vs_nso.png` | `vnrain/validate.py` |
| Table 5.7, Figure 5.5 | `sensitivity_hcmc_ka_99_9.csv`, `fig5_5_sensitivity_tornado.png` | `vnrain/validate.py` |
| Table 5.8, Figure 5.6 | `acm_summary.csv`, `fig5_7_acm_throughput_vs_p.png` | `vnrain/acm.py` |

ITU-Rpy (`itur==0.4.0`) is used only in `vnrain/validate.py` to cross-check our results;
the core model never imports it.

## Team

| Member | Student ID |
|---|---|
| Huynh Thai Hoa | SESEIU22016 |
| Tran Ngoc Hai Trieu | SESEIU24029 |
| Le Thao My | SESEIU23018 |

All data sources are listed in `data/provenance.csv`.
