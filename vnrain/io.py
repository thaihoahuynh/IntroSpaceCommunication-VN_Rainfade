"""Small helpers for reading the project's data files."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT_FIG = ROOT / "outputs" / "figures"
OUT_TAB = ROOT / "outputs" / "tables"


def read_csv(name: str) -> pd.DataFrame:
    """Read data/<name>, ignoring spaces after commas."""
    return pd.read_csv(DATA / name, skipinitialspace=True)


def load_sites() -> pd.DataFrame:
    """Earth-station sites: name, lat (deg N), lon (deg E), hs_km, hs_source."""
    return read_csv("sites.csv")
