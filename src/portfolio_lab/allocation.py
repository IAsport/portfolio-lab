"""Long-only allocations and independent first-order checks."""
import warnings

import numpy as np
from scipy.optimize import minimize
from sklearn.covariance import LedoitWolf

from .data import CFG

CAP = CFG["cap"]
TOL = 1e-5
NAMES = {"equal": "Équipondération", "minimum": "Variance minimale",
         "sharpe": "Sharpe maximal", "risk": "Risque égal"}


class Failure(RuntimeError):
    """No validated solution."""


def vertex(reward):
    """Maximize linear reward over the capped simplex."""
    if len(reward) * CAP < 1:
        raise ValueError("Infeasible cap")
    w = np.zeros(len(reward))
    left = 1.
    for i in np.argsort(-reward):
        w[i] = min(left, CAP)
        left -= w[i]
    return w


def estimates(sample):
    return sample.mean(axis=0) - CFG["risk_free"], LedoitWolf().fit(sample).covariance_


def contributions(w, cov):
    return w * (cov @ w) / (w @ cov @ w)


def solve(kind, mu, cov, penalty=0.):
    n = len(mu)
    start = np.full(n, 1 / n)
    if np.linalg.eigvalsh(cov).min() <= 1e-15:
        raise Failure("singular")
    matrix = cov / np.diag(cov).mean()
    mean = mu / max(np.abs(mu).max(), 1e-15)
    if kind == "sharpe":
        best = vertex(mean)
        if best @ mean <= 1e-12:
            raise Failure("no_positive_excess")
        start = best

    def objective(w):
        marginal = matrix @ w
        variance = w @ marginal
        if kind == "risk":
            value = .5 * np.log(variance) - np.log(w).mean()
            return value, marginal / variance - 1 / (n * w)
        if kind == "sharpe":
            gain = mean @ w
            return -gain / np.sqrt(variance), (gain * marginal / variance - mean) / np.sqrt(variance)
        return .5 * variance - penalty * (mean @ w), marginal - penalty * mean

    # SLSQP clips trial steps internally. Check final feasibility independently.
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", "Values in x were outside bounds", RuntimeWarning,
                                module=r"scipy\.optimize\._slsqp_py")
        result = minimize(objective, start, jac=True, method="SLSQP",
                      bounds=[(1e-9 if kind == "risk" else 0., CAP)] * n,
                      constraints={"type": "eq", "fun": lambda w: w.sum() - 1,
                                   "jac": lambda w: np.ones(n)},
                      options={"ftol": 1e-13, "maxiter": 500})
    w = result.x
    if not result.success or not np.isfinite(w).all():
        raise Failure("solver")
    if abs(w.sum() - 1) > 1e-9 or w.min() < 0 or w.max() > CAP + 1e-10:
        raise Failure("infeasible")
    if kind == "sharpe" and w @ mu <= 0:
        raise Failure("nonpositive_solution")
    _, gradient = objective(w)
    gap = abs(gradient @ (w - vertex(-gradient)))
    if not np.isfinite(gap) or gap > TOL:
        raise Failure("stationarity")
    return w, gap


def allocate(sample):
    mu, cov = estimates(sample)
    equal = np.full(len(mu), 1 / len(mu))
    solutions = {"equal": (equal, 0., "none")}
    for kind in ("minimum", "sharpe", "risk"):
        try:
            w, gap = solve(kind, mu, cov)
            solutions[kind] = w, gap, "none"
        except Failure as exc:
            w, gap, reason = solutions.get("minimum", solutions["equal"])
            target = "equal" if kind == "minimum" or reason != "none" else "minimum"
            solutions[kind] = w, gap, f"{exc}->{target}"
    return solutions, cov


def frontier(sample):
    mu, cov = estimates(sample)
    rows = []
    for penalty in np.r_[0., np.geomspace(.0001, 100, 100)]:
        w, gap = solve("minimum", mu, cov, penalty)
        rows.append(dict(volatility=np.sqrt(12 * w @ cov @ w),
                         expected=12 * w @ mu, gap=gap, **dict(zip(CFG["assets"], w))))
        if (vertex(mu) - w) @ mu < 1e-12:
            break
    return rows
