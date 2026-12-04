"""The O*NET -> occ1990dd_18 crosswalk of the exposure builder.

data/crosswalks/onet_to_occ1990dd.csv (all 923 O*NET occupations, 947 pairs; docs/DATA_CONSTRUCTION.md, section 4),
loaded as unique (O*NET code, occ1990dd_18) pairs, with afac2 = 1/k across a code's k destinations. The file is
checksum-checked, so a changed crosswalk stops the scripts that use it.
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

ROOT = next(p for p in Path(__file__).resolve().parents if (p / ".package-root").exists())
FILE = ROOT / "data" / "crosswalks" / "onet_to_occ1990dd.csv"
CHECKSUM = "78945be677b3bf964702f2f037c62167"
PAIRS, CODES = 947, 923


def load_revised() -> pd.DataFrame:
    digest = hashlib.md5(FILE.read_bytes()).hexdigest()
    assert digest == CHECKSUM, f"the crosswalk changed: {digest}"
    cw = pd.read_csv(FILE, dtype={"onet_soc_code": str})
    cw = cw[["onet_soc_code", "occ1990dd_18"]].drop_duplicates()
    cw["afac2"] = cw.groupby("onet_soc_code").occ1990dd_18.transform("size").rdiv(1.0)
    assert len(cw) == PAIRS and cw.onet_soc_code.nunique() == CODES, (len(cw), cw.onet_soc_code.nunique())
    return cw


def use_revised(builder):
    """Point an exposure_builder.ExposureBuilder at this crosswalk (its default); returns the builder."""
    builder.cw = load_revised()
    return builder
