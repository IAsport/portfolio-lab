"""Out-of-sample accounting with end-of-month rebalancing."""
import numpy as np
import pandas as pd
from threadpoolctl import threadpool_limits

from .allocation import NAMES, allocate, contributions, frontier
from .data import CFG


def drift(weights, realized):
    return weights * (1 + realized) / (1 + weights @ realized)


def turnover(target, before):
    return 0. if before is None else .5 * np.abs(target - before).sum()


def net(gross, rotation, bps):
    return (1 - rotation * bps / 10000) * (1 + gross) - 1


def drawdown(wealth):
    return wealth / np.maximum.accumulate(np.r_[100., wealth])[1:] - 1


def ratio(a, b):
    return a / b if b > 1e-15 else np.nan


def measure(frame):
    r = frame.net.to_numpy()
    nav = 100 * (1 + r).cumprod()
    vol = r.std(ddof=1) * np.sqrt(12)
    cagr = (nav[-1] / 100) ** (12 / len(r)) - 1
    worst = drawdown(nav).min()
    downside = np.sqrt(12 * np.mean(np.minimum(r, 0) ** 2))
    paid = np.r_[100., nav[:-1]] @ frame.fee_rate.to_numpy()
    return dict(start=frame.date.iloc[0], end=frame.date.iloc[-1], months=len(r),
                cagr=cagr, volatility=vol, sharpe=ratio(12 * r.mean(), vol),
                sortino=ratio(12 * r.mean(), downside), max_drawdown=worst,
                calmar=ratio(cagr, abs(worst)), annual_turnover=12 * frame.turnover.mean(),
                fees_per_100=paid, terminal=nav[-1], fallbacks=(frame.fallback != "none").sum())


def decisions(data):
    x = data.to_numpy()
    window = CFG["window"]
    records = []
    previous = {}
    for t in range(window, len(x)):
        choices, cov = allocate(x[t-window:t])
        for kind, (w, gap, reason) in choices.items():
            error = np.nan
            if w @ cov @ w > 0:
                error = np.abs(contributions(w, cov) - 1 / len(w)).max()
            records.append(dict(date=data.index[t], through=data.index[t-1], strategy=kind,
                                gross=w @ x[t], turnover=turnover(w, previous.get(kind)),
                                gap=gap, fallback=reason, max_rc_error=error,
                                **dict(zip(data.columns, w))))
            previous[kind] = drift(w, x[t])
    return pd.DataFrame(records)


def delayed(data, weights):
    """Shift the targets by one month, with a common free first investment."""
    rows = []
    for kind, g in weights.groupby("strategy", sort=False):
        before = None
        for (_, row), (month, r) in zip(g.iloc[:-1].iterrows(), data.iloc[CFG["window"]+1:].iterrows()):
            w = row[CFG["assets"]].to_numpy(float)
            rows.append(dict(strategy=kind, date=month, fallback=row.fallback,
                             gross=w @ r.values, turnover=turnover(w, before)))
            before = drift(w, r.values)
    return pd.DataFrame(rows)


def account(group, bps):
    frame = group[["date", "strategy", "gross", "turnover", "fallback"]].copy()
    frame["bps"] = bps
    frame["fee_rate"] = frame.turnover * bps / 10000
    frame["net"] = net(frame.gross, frame.turnover, bps)
    frame["wealth"] = 100 * (1 + frame.net).cumprod()
    frame["drawdown"] = drawdown(frame.wealth.to_numpy())
    return frame


def study(data):
    with threadpool_limits(limits=1):
        weights = decisions(data)
        curve = pd.DataFrame(frontier(data.iloc[-CFG["window"]:].to_numpy()))
    metrics, history, timing = [], [], []
    late = delayed(data, weights)
    for kind in NAMES:
        group = weights[weights.strategy == kind]
        current = group.iloc[1:].copy()
        current.iloc[0, current.columns.get_loc("turnover")] = 0.
        for lag, g in enumerate((current, late[late.strategy == kind])):
            timing.append(dict(strategy=kind, lag=lag, bps=10, **measure(account(g, 10))))
        for bps in CFG["costs_bps"]:
            r = account(group, bps)
            history.append(r)
            first = r.date < CFG["split"]
            for period, part in zip(("all", "first", "second"), (r, r[first], r[~first])):
                metrics.append(dict(period=period, strategy=kind, bps=bps, **measure(part)))
    return dict(metrics=pd.DataFrame(metrics), weights=weights,
                returns=pd.concat(history, ignore_index=True), frontier=curve,
                lag=pd.DataFrame(timing))
