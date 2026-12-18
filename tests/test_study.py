"""Numerical, chronological and accounting invariants."""
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

from portfolio_lab import allocation as opt, data
from portfolio_lab.study import decisions, drawdown, drift, measure, net, study, turnover


@pytest.fixture(scope="module")
def outputs():
    return study(data.load())


@pytest.mark.parametrize("defect", ["gap", "duplicate", "nan", "below", "missing", "infinite"])
def test_inputs(defect):
    frame = data.load()
    if defect == "gap":
        frame = frame.drop(frame.index[30])
    elif defect == "duplicate":
        frame.index = [frame.index[1], *frame.index[1:]]
    elif defect == "missing":
        frame = frame.iloc[:, :-1]
    else:
        frame.iloc[0, 0] = dict(nan=np.nan, below=-1, infinite=np.inf)[defect]
    with pytest.raises(ValueError):
        data.validate(frame)


def test_tampering(tmp_path, monkeypatch):
    path = tmp_path / "altered.csv"
    path.write_bytes(data.SNAP.read_bytes().replace(b"0.0259", b"0.0258"))
    monkeypatch.setattr(data, "SNAP", path)
    with pytest.raises(ValueError, match="digest"):
        data.load()


def test_constraints(outputs):
    for name in ["weights", "frontier"]:
        all_weights = outputs[name]
        w = all_weights[data.CFG["assets"]]
        assert w.min().min() >= 0 and w.max().max() <= .2 + 1e-10
        np.testing.assert_allclose(w.sum(axis=1), 1., atol=1e-9, rtol=0)
        assert all_weights.gap.between(0, opt.TOL).all()
    assert outputs["weights"].fallback.eq("none").all()
    for col in ["volatility", "expected"]:
        assert (np.diff(outputs["frontier"][col]) >= -1e-8).all()


@pytest.mark.parametrize("kind", ["risk", "minimum", "sharpe"])
def test_symmetric(kind):
    w, gap = opt.solve(kind, np.ones(10), np.eye(10))
    np.testing.assert_allclose(w, .1, atol=1e-6)
    assert gap < opt.TOL


def test_diagonal_risk_and_binding_cap():
    scale = np.linspace(1, 2, 10)
    cov = np.diag(scale**2)
    w, _ = opt.solve("risk", scale, cov)
    np.testing.assert_allclose(opt.contributions(w, cov), .1, atol=1e-6)
    cov[0, 0] = .001
    w, _ = opt.solve("risk", scale, cov)
    assert w[0] == pytest.approx(.2)
    assert opt.contributions(w, cov)[0] < .01


def test_no_feasible_positive_excess():
    mu = np.r_[.01, np.full(9, -.1)]
    with pytest.raises(opt.Failure, match="no_positive"):
        opt.solve("sharpe", mu, np.eye(10))
    sample = -np.abs(np.random.default_rng(42).normal(size=(60, 10)))
    picks, _ = opt.allocate(sample)
    assert picks["sharpe"][2] == "no_positive_excess->minimum"
    np.testing.assert_array_equal(picks["sharpe"][0], picks["minimum"][0])


def test_singular():
    picks, _ = opt.allocate(np.zeros((60, 10)))
    for kind in ("minimum", "risk", "sharpe"):
        assert picks[kind][2] == "singular->equal"
        np.testing.assert_allclose(picks[kind][0], .1)


@pytest.mark.parametrize("ok,level,error", [(False, .1, "solver"), (True, .3, "infeasible"),
                                          (True, .1, "stationarity")])
def test_bad_solver_output(monkeypatch, ok, level, error):
    monkeypatch.setattr(opt, "minimize", lambda *a, **k: SimpleNamespace(
        success=ok, x=np.full(10, level)))
    with pytest.raises(opt.Failure, match=error):
        opt.solve("minimum", np.ones(10), np.diag(np.arange(1., 11.)))


def test_no_lookahead(outputs):
    sample = data.load()
    sample.loc["2021-06":] *= -2
    new = decisions(sample)
    old = outputs["weights"]
    cols = data.CFG["assets"]
    past = old.date <= "2021-06"
    np.testing.assert_allclose(old.loc[past, cols], new.loc[past, cols], atol=1e-9)
    assert not np.allclose(old.loc[~past, cols], new.loc[~past, cols])
    assert old.through.iloc[0] == "2014-12"
    assert old.date.iloc[0] == "2015-01"


def test_rebalance_by_hand():
    target = np.array([.5, .5])
    before = drift(target, np.array([.2, -.2]))
    np.testing.assert_allclose(before, [.6, .4])
    assert turnover(target, None) == 0
    assert turnover(target, before) == pytest.approx(.1)
    assert net(.05, .1, 10) == pytest.approx(.049895)
    assert net(.05, .1, 0) == pytest.approx(.05)


def test_source_example(outputs):
    r = outputs["returns"].query("strategy == 'equal' and bps == 10")
    assert r.net.iloc[0] == pytest.approx(.01237)
    assert r.turnover.iloc[1] == pytest.approx(.006627023716625338)
    assert r.net.iloc[1] == pytest.approx(.013963280396762)


def test_initial_drawdown_and_annualization():
    np.testing.assert_allclose(drawdown([80, 120, 90, 130]), [-.2, 0, -.25, 0])
    x = pd.DataFrame(dict(date=["a", "b"], net=[-.1, .2], turnover=[0., .1],
                          fee_rate=[0., .001], fallback="none"))
    m = measure(x)
    assert m["volatility"] == pytest.approx(.3 * np.sqrt(6))
    assert m["cagr"] == pytest.approx(1.08**6 - 1)
    assert m["sharpe"] == pytest.approx(.6 / (.3 * np.sqrt(6)))
    assert m["sortino"] == pytest.approx(.6 / (.1 * np.sqrt(6)))
    assert m["calmar"] == pytest.approx(m["cagr"] * 10)
    assert m["fees_per_100"] == pytest.approx(.09)
    assert m["annual_turnover"] == pytest.approx(.6)
    x["net"] = 0.
    assert all(np.isnan(measure(x)[k]) for k in ("calmar", "sharpe", "sortino"))


def test_dates_and_fees(outputs):
    metrics = outputs["metrics"]
    assert len(metrics) == 36
    for _, g in metrics.groupby("period"):
        assert g.start.nunique() == g.end.nunique() == 1
        assert g.months.iloc[0] in (66, 132)
    lag = outputs["lag"]
    assert lag.start.eq("2015-02").all() and lag.months.eq(131).all()
    for _, g in outputs["returns"].groupby(["strategy", "bps"]):
        assert len(g) == 132 and g.fee_rate.iloc[0] == 0
        assert g.net.le(g.gross + 1e-14).all()
        if g.bps.iloc[0] == 0:
            np.testing.assert_allclose(g.net, g.gross, atol=1e-14)
