"""Common-breakpoint least squares for a shared, strictly increasing time grid."""

import numpy as np

from domain_reduction import (
    DEFAULT_REFINEMENTS,
    _denominator,
    _domain_coefficients,
    _gain_statistics,
    _recover_fit,
    domain_reduction_fit,
)


def _solve_dense(x, y):
    """Maximize the pooled gain on each knot interval (paper Section 2.1)."""
    a, b, baseline, means, slopes, xc, x_ss = _gain_statistics(x, y)
    coefficients = _domain_coefficients(x, x_ss)
    best_gain = -np.inf
    best_break = x[1]
    for t in range(1, len(x) - 2):
        c0, c1, c2, right, left = coefficients[t]
        d0 = _denominator(0., c0, c1, c2, right, left)
        d1 = 2 * (c2 * left - c1 * right)
        d2 = c1 + c2
        n0 = np.dot(a[t], a[t])
        n1 = 2 * np.dot(a[t], b[t])
        n2 = np.dot(b[t], b[t])
        width = x[t + 1] - x[t]

        # Express the derivative numerator in the local coordinate s / width.
        derivative = (
            n1 * d0 - n0 * d1,
            2 * (n2 * d0 - n0 * d2) * width,
            (n2 * d1 - n1 * d2) * width**2,
        )
        roots = np.polynomial.polynomial.polyroots(derivative)
        points = [0., width]
        points.extend(float(root.real) * width for root in roots
                      if np.isreal(root) and 0 < root.real < 1)

        for s in points:
            numerator = a[t] + b[t] * s
            gain = np.dot(numerator, numerator) / _denominator(s, c0, c1, c2, right, left)
            if gain > best_gain:
                best_gain, best_break = gain, x[t] + s

    support = np.arange(len(y))
    alpha, beta, delta, losses = _recover_fit(x, y, best_break, support, means, slopes, xc, x_ss)
    return {
        "shared_breakpoint": float(best_break),
        "C": float(baseline.sum()),
        "Cj": baseline,
        "feasible_loss": float(losses.sum()),
        "selected_support": support,
        "alpha": alpha,
        "left_slope": beta,
        "delta": delta,
        "losses_by_dimension": losses,
    }


def solve(x, y, k=None, refinements=DEFAULT_REFINEMENTS):
    """Fit the dense model or a sparse model with at most k changing channels.

    x has shape (T,) and y has shape (J, T). The objective uses the supplied
    response units. Coefficients are returned in the supplied time coordinates.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    if x.ndim != 1 or y.ndim != 2 or y.shape[1] != len(x) or len(x) < 4 or not len(y):
        raise ValueError("Expected x=(T,) and y=(J,T) with T >= 4 and J >= 1")
    if not np.isfinite(x).all() or not np.isfinite(y).all() or np.any(np.diff(x) <= 0):
        raise ValueError("Expected finite observations and strictly increasing times")
    if k is not None and (not isinstance(k, (int, np.integer)) or not 1 <= k <= len(y)):
        raise ValueError("Expected integer k from 1 through the number of channels")
    if k is not None and (not refinements or tuple(refinements) != tuple(sorted(set(refinements)))
                          or any(not isinstance(n, (int, np.integer)) or n < 0 for n in refinements)):
        raise ValueError("Expected strictly increasing nonnegative integer refinement depths")

    origin, time_scale = x[0], x[-1] - x[0]
    normalized_x = (x - origin) / time_scale
    offset = y.mean(axis=1)
    centered = np.ascontiguousarray(y - offset[:, None])
    result = (_solve_dense(normalized_x, centered) if k is None
              else domain_reduction_fit(normalized_x, centered, k, tuple(refinements)))

    result["shared_breakpoint"] = origin + time_scale * result["shared_breakpoint"]
    result["left_slope"] /= time_scale
    result["delta"] /= time_scale
    result["alpha"] += offset - origin * result["left_slope"]
    breakpoint = result["shared_breakpoint"]
    result["right_slope"] = result["left_slope"] + result["delta"]
    result["left_intercept"] = result["alpha"].copy()
    result["right_intercept"] = result["alpha"] - result["delta"] * breakpoint
    result["continuity_value"] = result["alpha"] + result["left_slope"] * breakpoint
    return result
