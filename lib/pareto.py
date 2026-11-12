"""Pareto dominance in raw units (no normalisation: dominance is invariant to
any monotone rescaling of an objective, so rescaling adds nothing)."""
import numpy as np


def to_min(X, directions):
    """Flip 'max' objectives so that every column is minimised."""
    X = np.asarray(X, float).copy()
    for j, d in enumerate(directions):
        if d == "max":
            X[:, j] = -X[:, j]
    return X


def dominates(a, b):
    return np.all(a <= b) and np.any(a < b)


def nondominated_ranks(Xmin):
    """Non-dominated sorting: rank 1 = Pareto frontier, rank 2 = next layer..."""
    n = len(Xmin); rank = np.zeros(n, int); remaining = set(range(n)); r = 1
    while remaining:
        front = [i for i in remaining if not any(dominates(Xmin[j], Xmin[i]) for j in remaining if j != i)]
        for i in front:
            rank[i] = r
        remaining -= set(front); r += 1
    return rank


def explain(Xmin, names, cols, directions, Xraw):
    """Criterion-level explanation: for each dominated alternative, who dominates
    it and by what margins; for each frontier member, the objectives on which no
    other alternative is at least as good (why it cannot be dropped)."""
    n = len(names); out = {}
    for i in range(n):
        doms = [j for j in range(n) if j != i and dominates(Xmin[j], Xmin[i])]
        if doms:
            parts = []
            for j in doms:
                m = ", ".join(f"{c} {Xraw[j, k]:g} vs {Xraw[i, k]:g}" for k, c in enumerate(cols) if Xmin[j, k] < Xmin[i, k])
                parts.append(f"dominated by {names[j]} ({m})")
            out[names[i]] = "; ".join(parts)
        else:
            best = [cols[k] for k in range(len(cols)) if all(Xmin[i, k] < Xmin[j, k] for j in range(n) if j != i)]
            out[names[i]] = "non-dominated" + (f"; uniquely best on {', '.join(best)}" if best else "; trade-off position (best on no single objective)")
    return out


def perturb_membership(X, directions, sd, n_sim=10000, seed=2026):
    """Monte Carlo frontier-membership probability under indicator uncertainty.
    sd: array (n x m) of absolute standard deviations."""
    rng = np.random.default_rng(seed); n = len(X); cnt = np.zeros(n)
    for _ in range(n_sim):
        Xs = X + rng.normal(0, 1, X.shape) * sd
        cnt += nondominated_ranks(to_min(Xs, directions)) == 1
    return cnt / n_sim
