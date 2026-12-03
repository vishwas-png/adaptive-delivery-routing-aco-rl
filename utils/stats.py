"""
Statistics helpers (Stage 7b, after mid-sem).

The question every comparison asks
-----------------------------------
"Method A was faster than method B on average. Is that a REAL difference,
or could it just be luck from which random cities we happened to test?"

How we answer it
----------------
Every method is run on the SAME cities (same seeds), so we compare them city by city
("paired" comparison). For each city: saved = time(B) - time(A). Positive = A was faster.

1. Wilcoxon signed-rank test (Wilcoxon 1945). It looks at the city-by-city differences and
   asks: if A and B were really equally good, how likely is a pattern of wins and losses at
   least this one-sided? That probability is the p-value.
     p < 0.05  -> we call the difference "real" (statistically significant).
     p >= 0.05 -> "could be luck": we cannot claim a difference.
   Why Wilcoxon and not the t-test: it does not assume the differences follow a bell curve,
   and ours do not (many exact ties at 0, a few big wins). Cities where A and B tie exactly
   carry no information about which is better, so the test leaves them out.

2. 95% confidence interval of the average saving (bootstrap: resample the cities 10,000 times).
   In words: "the true average saving is very likely between LOW and HIGH minutes".

3. Holm correction. If we run 10 tests, about 1 in 20 can look "real" by pure luck. Holm
   (1979) raises the bar for each p-value so that, across ALL tests of one experiment,
   the chance of even one false "real" stays below 5%. We report this corrected p-value.
"""

import numpy as np
from scipy.stats import wilcoxon

TIE = 1e-6      # minutes; smaller differences are computer rounding, treated as exact ties


def paired_compare(a, b, n_boot=10_000, seed=0):
    """
    a, b: times of method A and method B on the same cities (same order).
    Returns a dict: n, mean_saved (positive = A faster), ci_low, ci_high,
    a_better, tie, a_worse, p (Wilcoxon, two-sided).
    """
    a, b = np.asarray(a, float), np.asarray(b, float)
    saved = b - a
    saved[np.abs(saved) < TIE] = 0.0
    n = len(saved)

    rng = np.random.default_rng(seed)
    boot = saved[rng.integers(0, n, size=(n_boot, n))].mean(axis=1)
    ci_low, ci_high = np.percentile(boot, [2.5, 97.5])

    nonzero = saved[saved != 0]
    p = 1.0 if len(nonzero) == 0 else float(wilcoxon(nonzero).pvalue)
    return {"n": n, "mean_saved": float(saved.mean()), "ci_low": float(ci_low), "ci_high": float(ci_high),
            "a_better": int((saved > 0).sum()), "tie": int((saved == 0).sum()),
            "a_worse": int((saved < 0).sum()), "p": p}


def holm(pvalues):
    """Holm-corrected p-values, in the same order as given."""
    p = np.asarray(pvalues, float)
    order = np.argsort(p)
    m = len(p)
    corrected = np.empty(m)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, (m - rank) * p[i])     # never smaller than the previous one
        corrected[i] = min(1.0, running)
    return corrected


def verdict(mean_saved, p_corrected, alpha=0.05):
    """The result in plain words."""
    if p_corrected >= alpha:
        return "could be luck"
    return "A really faster" if mean_saved > 0 else "A really slower"
