"""Shared statistics helpers (numpy/scipy only)."""
import numpy as np
from scipy.stats import binomtest, norm


def wilson_ci(k, n, conf=0.95):
    """Wilson score interval for a binomial proportion k/n."""
    if n == 0:
        return (np.nan, np.nan)
    z = norm.ppf(1 - (1 - conf) / 2)
    p = k / n
    den = 1 + z ** 2 / n
    centre = (p + z ** 2 / (2 * n)) / den
    half = z * np.sqrt(p * (1 - p) / n + z ** 2 / (4 * n ** 2)) / den
    return (centre - half, centre + half)


def kripp_alpha_nominal(data):
    """Krippendorff's alpha (nominal) for a units x coders array.
    Missing values are np.nan. Returns np.nan when undefined."""
    data = np.asarray(data, dtype=float)
    values = np.unique(data[~np.isnan(data)])
    if len(values) < 2:
        return np.nan
    idx = {v: i for i, v in enumerate(values)}
    k = len(values)
    o = np.zeros((k, k))
    for row in data:
        r = row[~np.isnan(row)]
        m = len(r)
        if m < 2:
            continue
        for a in range(m):
            for b in range(m):
                if a != b:
                    o[idx[r[a]], idx[r[b]]] += 1.0 / (m - 1)
    n_c = o.sum(axis=1)
    n = n_c.sum()
    if n <= 1:
        return np.nan
    d_o = o.sum() - np.trace(o)
    d_e = (n * n - (n_c ** 2).sum()) / (n - 1)
    if d_e == 0:
        return np.nan
    return 1.0 - d_o / d_e


def bootstrap_alpha(data, n_boot=10000, seed=2026, conf=0.95):
    """Percentile bootstrap CI for alpha, resampling units.
    Returns (alpha, lo, hi, share_of_defined_resamples)."""
    data = np.asarray(data, dtype=float)
    rng = np.random.default_rng(seed)
    a0 = kripp_alpha_nominal(data)
    n = data.shape[0]
    vals = []
    for _ in range(n_boot):
        a = kripp_alpha_nominal(data[rng.integers(0, n, n)])
        if not np.isnan(a):
            vals.append(a)
    if not vals:
        return a0, np.nan, np.nan, 0.0
    lo, hi = np.percentile(vals, [(1 - conf) / 2 * 100, (1 + conf) / 2 * 100])
    return a0, lo, hi, len(vals) / n_boot


def cohen_kappa(a, b):
    a = np.asarray(a, float); b = np.asarray(b, float)
    po = np.mean(a == b)
    pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return np.nan if pe == 1 else (po - pe) / (1 - pe)


def mcnemar_exact(b, c):
    """Exact two-sided McNemar test on discordant counts b, c."""
    if b + c == 0:
        return 1.0
    return min(1.0, binomtest(min(b, c), b + c, 0.5).pvalue)


def _clusters(n, groups):
    groups = np.arange(n) if groups is None else np.asarray(groups)
    uniq = np.unique(groups)
    return uniq, {g: np.where(groups == g)[0] for g in uniq}


def bootstrap_metric(y_true, y_pred, metric, groups=None, n_boot=5000, seed=2026, conf=0.95):
    """Percentile CI for metric(y_true, y_pred); resamples clusters if groups given."""
    y_true = np.asarray(y_true); y_pred = np.asarray(y_pred)
    rng = np.random.default_rng(seed)
    uniq, mem = _clusters(len(y_true), groups)
    vals = []
    for _ in range(n_boot):
        ix = np.concatenate([mem[g] for g in rng.choice(uniq, len(uniq))])
        v = metric(y_true[ix], y_pred[ix])
        if v == v:
            vals.append(v)
    point = metric(y_true, y_pred)
    if not vals:
        return point, np.nan, np.nan
    lo, hi = np.percentile(vals, [(1 - conf) / 2 * 100, (1 + conf) / 2 * 100])
    return point, lo, hi


def paired_bootstrap_diff(y_true, pred_a, pred_b, metric, groups=None, n_boot=5000, seed=2026):
    """Paired cluster bootstrap of metric(A) - metric(B). Returns (diff, lo, hi, p)."""
    y_true = np.asarray(y_true); pa = np.asarray(pred_a); pb = np.asarray(pred_b)
    rng = np.random.default_rng(seed)
    uniq, mem = _clusters(len(y_true), groups)
    diffs = []
    for _ in range(n_boot):
        ix = np.concatenate([mem[g] for g in rng.choice(uniq, len(uniq))])
        d = metric(y_true[ix], pa[ix]) - metric(y_true[ix], pb[ix])
        if d == d:
            diffs.append(d)
    diffs = np.array(diffs)
    d0 = metric(y_true, pa) - metric(y_true, pb)
    if not len(diffs):
        return d0, np.nan, np.nan, np.nan
    p = min(1.0, 2 * min(np.mean(diffs <= 0), np.mean(diffs >= 0)))
    lo, hi = np.percentile(diffs, [2.5, 97.5])
    return d0, lo, hi, p
