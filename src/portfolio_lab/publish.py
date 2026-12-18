"""Render the study from one set of results and verify saved artifacts."""
import json
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd
from PIL import Image

from .allocation import NAMES, TOL
from .data import CFG
from .figures import COLORS, figures

HERE = Path(__file__).parent
REPORT = "report/portfolio-lab.html"


def number(value, digits=2):
    if not np.isfinite(value):
        return "non défini"
    return f"{value:.{digits}f}".replace(".", ",")


def pct(value):
    return number(100 * value) + " %"


def readme(d):
    m = d["metrics"]
    full = m.query("period == 'all' and bps == 10").set_index("strategy")
    e, v, s, r = (full.loc[k] for k in NAMES)
    rows = []
    for key, name in NAMES.items():
        a = full.loc[key]
        cells = [name, pct(a.cagr), pct(a.volatility), number(a.sharpe), pct(a.max_drawdown),
                 pct(a.annual_turnover), number(a.fees_per_100), number(a.terminal)]
        rows.append("| " + " | ".join(cells) + " |")
    table = "\n".join(rows)
    costs = m.query("period == 'all' and strategy == 'minimum'")
    free = m.query("period == 'all' and bps == 0").set_index("strategy")
    free_gap = free.loc["equal", "terminal"] - free.loc["minimum", "terminal"]
    count = int(full.fallbacks.sum())
    runs = len(d["weights"].query("strategy != 'equal'"))
    solver_note = (f"Le solveur a convergé sans repli pour les {runs} optimisations."
                   if not count else f"Le solveur a dû se replier {count} fois sur {runs} optimisations.")
    halves = m.query("period != 'all' and bps == 10 and strategy == 'minimum'")
    risk = d["weights"].query("strategy == 'risk'")
    return (HERE / "overview.md.in").read_text("utf8").format(
        table=table, e_vol=pct(e.volatility), v_vol=pct(v.volatility),
        free_gap=number(free_gap), free_score=number(free.loc["minimum", "sharpe"], 3),
        high_score=number(costs.set_index("bps").loc[25, "sharpe"], 3),
        e_final=number(e.terminal), v_final=number(v.terminal),
        v_score=number(v.sharpe), e_score=number(e.sharpe),
        s_score=number(s.sharpe), s_turn=pct(s.annual_turnover), v_fee=number(v.fees_per_100),
        v_turn=pct(v.annual_turnover), difference=number(e.terminal-v.terminal),
        first=number(halves.sharpe.iloc[0]), second=number(halves.sharpe.iloc[1]),
        solver_note=solver_note, error=number(100*risk.max_rc_error.max()),
        en_gap=f"{e.terminal-v.terminal:.2f}",
        en_v=f"{v.sharpe:.2f}", en_e=f"{e.sharpe:.2f}")


def dashboard(d):
    scenarios = {}
    for fee in CFG["costs_bps"]:
        bundle = []
        for key in NAMES:
            frame = d["returns"].query("strategy == @key and bps == @fee")
            metrics = d["metrics"].query("period == 'all' and strategy == @key and bps == @fee")
            values = [np.r_[100, frame.wealth], np.r_[0, 100*frame.drawdown],
                      np.r_[0, 100*frame.net], np.r_[0, 100*frame.turnover]]
            bundle.append(dict(metrics=json.loads(metrics.to_json(orient="records"))[0],
                               values=[v.round(8).tolist() for v in values]))
        scenarios[fee] = bundle
    data = dict(names=list(NAMES.values()), colors=COLORS, dates=["2014-12", *frame.date],
                scenarios=scenarios)
    return (HERE / "dashboard.html.in").read_text("utf8").replace(
        "__DATA__", json.dumps(data, ensure_ascii=False, allow_nan=False, separators=(",", ":")))


def render(d, root=Path(".")):
    for folder in ("results", "figures", "report"):
        (root / folder).mkdir(exist_ok=True)
    for name, frame in d.items():
        frame.to_csv(root / f"results/{name}.csv", index=False, lineterminator="\n",
                     na_rep="non défini", float_format="%.12g")
    (root / "README.md").write_text(readme(d), "utf8", newline="\n")
    (root / REPORT).write_text(dashboard(d), "utf8", newline="\n")
    figures(d, root / "figures")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def verify(d):
    for name in ("weights", "frontier"):
        frame = d[name]
        w = frame[CFG["assets"]].values
        require(np.max(abs(w.sum(axis=1)-1)) <= 1e-9 and w.min() >= 0 and
                w.max() <= CFG["cap"] + 1e-10 and frame.gap.max() <= TOL, name)
    for doc in ["README.md", "data/README.md", "RESEARCH.md", "THIRD_PARTY_NOTICES.md"]:
        path = Path(doc)
        for link in re.findall(r"\]\(([^)]+)\)", path.read_text("utf8")):
            if not link.startswith("https://"):
                require((path.parent / link).exists(), link)
    with TemporaryDirectory() as temp:
        root = Path(temp)
        render(d, root)
        for expected in root.rglob("*"):
            if not expected.is_file():
                continue
            actual = expected.relative_to(root)
            if actual.suffix == ".csv":
                pd.testing.assert_frame_equal(pd.read_csv(actual), pd.read_csv(expected),
                                              atol=1e-8, rtol=1e-7, check_exact=False)
            elif actual.suffix == ".png":
                with Image.open(actual) as image:
                    require(image.mode == "RGB" and not image.info and not image.getexif(), actual)
                    require(image.width >= 1500 and image.height >= 700, actual)
                    image.load()
                with Image.open(actual) as image:
                    image.verify()
            elif actual == Path(REPORT):
                def unpack(path):
                    text = path.read_text("utf8")
                    payload = re.search(r"const data=(.*);\n", text)[1]
                    return text.replace(payload, ""), json.loads(payload)
                html, a = unpack(actual)
                template, b = unpack(expected)
                require(html == template and a.keys() == b.keys(), actual)
                for key in ("dates", "colors", "names"):
                    require(a[key] == b[key], key)
                require(a["scenarios"].keys() == b["scenarios"].keys(), "fees")
                for fee, series in b["scenarios"].items():
                    for x, y in zip(a["scenarios"][fee], series, strict=True):
                        np.testing.assert_allclose(x["values"], y["values"], atol=1e-5, rtol=1e-7)
                        pd.testing.assert_frame_equal(pd.DataFrame([x["metrics"]]),
                                                      pd.DataFrame([y["metrics"]]),
                                                      atol=1e-8, rtol=1e-7, check_exact=False)
            else:
                require(actual.read_text("utf8") == expected.read_text("utf8"), actual)
    print("OK | snapshot, constraints, links, CSV, README, PNG and offline HTML")
