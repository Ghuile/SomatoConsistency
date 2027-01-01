"""Paired contrast of two scoring rules. NumPy 2.3.5. No study records.

Pass two aligned sequences of families. Each family is a matrix of
prediction minus target, with rows for fits and columns for members.
Both sequences must use identical person, seed and member order.
"""
import numpy as np


def effects(m1, m2):
    """Return differences in member MAE, centre MAE and their difference.

    The result has axes person, fit and score. Equal weighting starts
    inside each family. Different people can have different family sizes.
    """
    if len(m1) != len(m2) or not len(m1):
        raise ValueError("One family per method and person is required")
    result = []
    for first, second in zip(m1, m2, strict=True):
        x, y = (np.asarray(z, dtype=np.float64) for z in (first, second))
        if x.ndim != 2 or y.shape != x.shape or x.shape[0] < 1 or x.shape[1] < 2:
            raise ValueError("Expected aligned fit by member arrays")
        if result and len(x) != len(result[0]):
            raise ValueError("Missing paired fit")
        if not np.isfinite(x).all() or not np.isfinite(y).all():
            raise ValueError("Non-finite input")
        a = np.abs(y).mean(axis=1) - np.abs(x).mean(axis=1)
        b = np.abs(y.mean(axis=1)) - np.abs(x.mean(axis=1))
        result.append(np.column_stack((a, b, a - b)))
    return np.stack(result)


def crossed(cells, draws=5000, stream=2026110111):
    """Share each draw across both methods and scores. Preserve repeats."""
    n, s, scores = cells.shape
    if not n or not s or scores != 3 or draws < 1 or not np.isfinite(cells).all():
        raise ValueError("Invalid design")
    rng = np.random.Generator(np.random.PCG64(stream))
    for _ in range(draws):
        people = rng.integers(n, size=n)
        fits = rng.integers(s, size=s)
        yield cells[people].mean(axis=0)[fits].mean(axis=0)


def summary(m1, m2, draws=5000, stream=2026110111):
    """Return estimate, lower and upper rows. No participant output."""
    cells = effects(m1, m2)
    limits = np.quantile(list(crossed(cells, draws, stream)),
                         (0.025, 0.975), axis=0, method="linear")
    return np.vstack((cells.mean(axis=(0, 1)), limits))

