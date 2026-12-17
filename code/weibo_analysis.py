"""Estimate the association between mean sleep-period SET and heat-disrupted sleep in Beijing."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.special import expit
from scipy.stats import norm


SOURCE = Path(__file__).resolve().parents[1] / "figure/figure3/source_data/analysis_posts_beijing.csv"
EXPOSURE = "exposure_1km_meanSET_C"
OUTCOME = "heat_disrupted_sleep"


def fit_primary(posts):
    """Logistic regression per SD of 1-km mean SET, adjusted for POI, clustered by user."""
    matched = posts.dropna(subset=[EXPOSURE]).copy()
    exposure = matched[EXPOSURE]
    sd = exposure.std()
    if not np.isfinite(sd) or sd <= 0:
        raise ValueError("Expected a positive sample SD for mean SET")
    if not matched.poi_class.isin(["residential", "university", "other"]).all():
        raise ValueError("Unknown posting-place category")
    if matched.user_id.isna().any() or not matched[OUTCOME].isin([0, 1]).all():
        raise ValueError("Invalid user key or outcome")

    # Residential locations are the reference category.
    x = np.column_stack([
        (exposure - exposure.mean()) / sd,
        matched.poi_class.eq("university"),
        matched.poi_class.eq("other"),
        np.ones(len(matched)),
    ]).astype(float)
    y = matched[OUTCOME].to_numpy(float)
    n, k = x.shape
    beta = np.zeros(k)
    for _ in range(100):
        p = expit(x @ beta)
        info = x.T @ (x * (p * (1 - p))[:, None])
        step = np.linalg.solve(info, x.T @ (y - p))
        beta += step
        if np.max(np.abs(step)) < 1e-10:
            break
    else:
        raise RuntimeError("Logistic regression did not converge")

    p = expit(x @ beta)
    inv = np.linalg.pinv(x.T @ (x * (p * (1 - p))[:, None]))
    scores = pd.DataFrame(x * (y - p)[:, None]).groupby(matched.user_id.to_numpy()).sum().to_numpy()
    groups = len(scores)
    if groups <= 1 or n <= k:
        raise ValueError("Insufficient observations for user-clustered inference")
    correction = groups / (groups - 1) * (n - 1) / (n - k)
    covariance = correction * inv @ (scores.T @ scores) @ inv
    se = np.sqrt(covariance[0, 0])
    return dict(n=n, cases=int(y.sum()), users=groups, sd=sd, odds_ratio=np.exp(beta[0]),
                lower=np.exp(beta[0] - 1.96 * se), upper=np.exp(beta[0] + 1.96 * se),
                p_value=2 * norm.sf(abs(beta[0] / se)))


def main():
    result = fit_primary(pd.read_csv(SOURCE))
    print("Beijing, 1 km mean sleep-period SET")
    print("Posts: {n} ({cases} heat-disrupted sleep), users: {users}".format(**result))
    print("OR per SD ({sd:.3f} °C): {odds_ratio:.3f} "
          "(95% CI {lower:.3f}–{upper:.3f}), P = {p_value:.5f}".format(**result))


if __name__ == "__main__":
    main()
