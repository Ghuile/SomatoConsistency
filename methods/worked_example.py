"""Two invented people, two paired fits and families of two and three members."""
import numpy as np

import sc_reanalysis01_metrics as metrics
from paired import Design


def main():
    if not __debug__:
        raise RuntimeError("Use ordinary Python with assertions enabled.")
    # Rows are fits. Values are residuals, so both artificial targets are zero.
    m1 = (np.array([[-4, 4], [2, -2]]), np.array([[-1, 1, 1], [3, -3, -3]]))
    m2 = (np.array([[1, 1], [2, 2]]), np.array([[1, 1, 1], [1, 1, 1]]))

    def scores(method):
        by_person = [metrics.finite_family_metrics(members, 0) for members in method]
        member_mae = np.column_stack([values[4] for values in by_person])
        centre_mae = np.abs(np.column_stack([values[0] for values in by_person]))
        original = np.column_stack([members[:, 0] for members in method])
        fixed_mae = np.abs(original.mean(axis=0, keepdims=True))
        return member_mae, centre_mae, fixed_mae

    a, ca, fa = scores(m1)
    b, cb, fb = scores(m2)
    assert a.mean() == 2.5 and b.mean() == 1.25
    assert np.abs(np.hstack(m1)).mean() == 2.4
    assert np.all(ca <= a) and np.all(cb <= b)
    np.testing.assert_allclose([ca.mean(), cb.mean()], [1/3, 1.25])

    people = ["A", "B"]
    paired = Design(people, [1, 2], 17, 100, metrics)
    estimate, draws = paired.compare(a, b)
    explicit = [np.mean([b[s, p] - a[s, p] for s in fits for p in sample])
                for sample, fits in zip(paired.ix, paired.jx, strict=True)]
    np.testing.assert_allclose(draws, explicit)
    assert estimate["delta"] == -1.25
    assert paired.compare(ca, cb)[0]["delta"] > 0

    fixed = Design(people, [], 17, 100, metrics)
    result, draws = fixed.compare(fa, fb)
    assert fixed.jx is None and result["delta"] == 0.25
    np.testing.assert_allclose(draws, (fb - fa)[0, fixed.ix].mean(axis=1))
    try:
        paired.compare(a, b[:, :1])
    except ValueError:
        pass
    else:
        raise AssertionError("A missing paired score went undetected.")

    print(f"Member MAE, equal people  {a.mean():.3f} -> {b.mean():.3f}")
    print(f"Member MAE, pooled M1     {np.abs(np.hstack(m1)).mean():.3f}")
    print(f"MAE of family mean       {ca.mean():.3f} -> {cb.mean():.3f}")
    print(f"Fixed original MAE       {fa.mean():.3f} -> {fb.mean():.3f}")
    print("100 crossed and 100 people-only draws agree. Incomplete pair rejected.")


if __name__ == "__main__":
    main()
