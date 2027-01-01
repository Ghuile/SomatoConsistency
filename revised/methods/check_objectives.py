"""Check the manuscript's training objectives on invented numbers only.

Run from the reader root with python -B -S methods/check_objectives.py.
Each row contains one target, a tuple of predictions and a compatibility mask.
All values are in standardised units. No study files or model are needed.
"""

from fractions import Fraction as F
from statistics import mean, pvariance


def smooth_l1(u):
    """Equation 1 uses a threshold of one in standardised units."""
    u = abs(F(u))
    return u * u / 2 if u < 1 else u - F(1, 2)


def terms(batch):
    """Return the supervised term and the two alternative variance penalties."""
    supervised, eligible, everyone = [], [], []
    for target, values, mask in batch:
        if not values or len(values) != len(mask):
            raise ValueError("Each prediction needs a compatibility flag")
        z = tuple(map(F, values))
        supervised.append(mean(smooth_l1(x - target) for x in z))
        compatible = [x for x, keep in zip(z, mask) if keep]
        if len(compatible) >= 2:
            eligible.append(pvariance(compatible))
        everyone.append(pvariance(z))
    if not supervised:
        raise ValueError("Empty batch")
    return mean(supervised), mean(eligible) if eligible else F(0), mean(everyone)


def check(name, actual, expected):
    if actual != expected:
        raise AssertionError(f"{name} gave {actual!r}, expected {expected!r}")


def main():
    check("smooth L1", [smooth_l1(x) for x in (F(-1, 2), 1, F(3, 2))],
          [F(1, 8), F(1, 2), F(1)])
    batch = [
        (0, (2, -1, 1), (False, True, True)),
        (1, (0, 3), (True, True)),
        (-1, (-2,), (True,)),
    ]
    # Person means are 5/6, 1 and 1/2. Pooling all six slots gives 5/6.
    supervised, eq2, eq3 = terms(batch)
    check("equal people", supervised, F(7, 9))
    # Compatible variances are 1 and 9/4. The singleton is ineligible.
    check("Equation 2", eq2, F(13, 8))
    # All-slot variances are 14/9, 9/4 and 0, with all three people included.
    check("Equation 3", eq3, F(137, 108))
    check("M2 at unit weight", supervised + eq2, F(173, 72))

    # Changing only compatibility changes Equation 2, leaving the other terms fixed.
    unmasked = [(0, (2, -1, 1), (True, True, True)), *batch[1:]]
    check("mask", terms(unmasked), (supervised, F(137, 72), eq3))
    check("no eligible people", terms([(0, (0, 2), (False, True))]),
          (F(3, 4), F(0), F(1)))

    # Split after person one. Supervision averages three people, the penalty two.
    a, b = terms(batch[:1]), terms(batch[1:])
    accumulated = (a[0] + 2 * b[0]) / 3 + (a[1] + b[1]) / 2
    check("full-batch denominators", accumulated, supervised + eq2)

    originals = [(t, (z[0],), (q[0],)) for t, z, q in batch]
    repeated = [(t, (z[0],) * len(z), q) for t, z, q in batch]
    check("M0 repeated slots", terms(repeated)[0], terms(originals)[0])
    print("PASS  Equations 1-3, compatibility, full-batch weights and M0 repetition")
    print(f"Artificial batch    supervised {supervised}    Eq 2 {eq2}    Eq 3 {eq3}")


if __name__ == "__main__":
    main()
