"""Synthetic exercise only. Adapted from the December worked example."""
import unittest
import numpy as np
from interaction import effects, crossed, summary

# Entirely artificial residuals with two people, two fits and two or three
# members. The target is zero throughout. Each row represents one fit.
FIRST = (np.array([[-4., 4.], [2., -2.]]),
         np.array([[-1., 1., 1.], [3., -3., -3.]]))
SECOND = (np.array([[1., 1.], [2., 2.]]),
          np.array([[1., 1., 1.], [1., 1., 1.]]))


class Synthetic(unittest.TestCase):
    def test_order_and_weights(self):
        def scores(example):
            a = np.mean([np.mean(np.abs(f)) for f in example])
            b = np.mean([np.mean(np.abs(f.mean(1))) for f in example])
            return a, b
        self.assertEqual(np.mean(np.abs(np.hstack(FIRST))), 2.4)
        np.testing.assert_allclose(scores(FIRST), (2.5, 1 / 3))
        np.testing.assert_allclose(scores(SECOND), (1.25, 1.25))
        self.assertNotEqual(*scores(FIRST))
        # Opposite contrasts arise from delivering a member or the mean.
        np.testing.assert_allclose(effects(FIRST, SECOND).mean((0, 1)),
                                   (-1.25, 11 / 12, -13 / 6))

    def test_shared_cartesian_draws(self):
        rng = np.random.Generator(np.random.PCG64(17))
        expected = []
        for _ in range(100):
            people = rng.integers(2, size=2)
            fits = rng.integers(2, size=2)
            rows = []
            for i in people:
                for j in fits:
                    x, y = FIRST[i][j], SECOND[i][j]
                    rows.append([np.abs(y).mean() - np.abs(x).mean(),
                                 abs(y.mean()) - abs(x.mean())])
            a, b = np.mean(rows, axis=0)
            expected.append([a, b, a - b])
        got = list(crossed(effects(FIRST, SECOND), 100, 17))
        np.testing.assert_allclose(got, expected, atol=1e-14)
        lo, hi = np.quantile(expected, [0.025, 0.975], axis=0, method="linear")
        np.testing.assert_allclose(summary(FIRST, SECOND, 100, 17)[1:], [lo, hi], atol=1e-14)
        self.assertFalse(np.allclose([lo[2], hi[2]], [lo[0] - lo[1], hi[0] - hi[1]]))

    def test_identical_predictions_and_sign(self):
        np.testing.assert_array_equal(summary(FIRST, FIRST, 100, 17), np.zeros((3, 3)))
        np.testing.assert_allclose(summary(SECOND, FIRST, 100, 17),
                                   -summary(FIRST, SECOND, 100, 17)[[0, 2, 1]])
        # Same sign with nonzero range still gives no averaging gain.
        self.assertEqual(effects([[[1., 5.]]], [[[3., 3.]]])[0, 0, 2], 0)

    def test_damaged_pairs(self):
        for bad in [SECOND[:1], (SECOND[0], SECOND[1][:, :2]),
                    (SECOND[0], SECOND[1][:1]), (SECOND[0] * np.nan, SECOND[1])]:
            with self.assertRaises(ValueError):
                effects(FIRST, bad)


if __name__ == "__main__":
    unittest.main(verbosity=2)

