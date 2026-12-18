"""Validate and freeze PivotalPath monthly returns."""
import hashlib
import json
from pathlib import Path
import tomllib

import numpy as np
import pandas as pd

CFG = tomllib.loads(Path("config/study.toml").read_text("utf8"))
SNAP = Path("data/snapshot.csv")
MANIFEST = Path("data/manifest.json")
SOURCE = "https://github.com/pivotalpath/publicdata"
REV = "554dc4ee4a0ecdb31bbd6c44a6a1c7b913e3b726"
RAW_SHA = "7ef553dd478ce68f676c5094a3387b5ba58e09784d16a6ba035e00f3420e2884"


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def validate(frame):
    expected = pd.period_range(CFG["start"], CFG["end"], freq="M").astype(str)
    if list(frame.columns) != CFG["assets"] or not frame.index.equals(expected):
        raise ValueError("Invalid universe, duplicate or missing month")
    values = frame.to_numpy(dtype=float)
    if not np.isfinite(values).all() or (values <= -1).any():
        raise ValueError("Invalid monthly return")
    return frame


def metadata():
    return dict(source=SOURCE + "/blob/" + REV + "/index_return.csv",
                provider="PivotalPath", license="CC BY-NC 4.0", as_of="2026-11",
                extracted="2026-12-18", start=CFG["start"], end=CFG["end"],
                columns=["date", *CFG["assets"]], currency="USD",
                units="calendar month YYYY-MM, simple decimal returns net of fund fees",
                transformation="select dates and non-composite indices, pivot mtd, no imputation",
                raw_sha256=RAW_SHA, sha256=digest(SNAP), encoding="UTF-8, LF")


def freeze(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != RAW_SHA:
        raise ValueError("Unexpected upstream version")
    raw = pd.read_csv(path)
    frame = raw.pivot(index="date", columns="id", values="mtd")
    frame = frame.drop(columns="iHFC").loc[CFG["start"]:CFG["end"]]
    validate(frame).to_csv(SNAP, lineterminator="\n")
    MANIFEST.write_text(json.dumps(metadata(), indent=2) + "\n", "utf8", newline="\n")


def load():
    if json.loads(MANIFEST.read_text("utf8")) != metadata():
        raise ValueError("Snapshot digest or metadata mismatch")
    return validate(pd.read_csv(SNAP, index_col="date"))


if __name__ == "__main__":
    import sys
    freeze(Path(sys.argv[1]))
