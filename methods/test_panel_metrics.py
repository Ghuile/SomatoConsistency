"""Tiny analytic cases. No external inputs, models, rendering or file access."""
import unittest

import numpy as np

from panel_metrics import mask_change, mask_summary, regional_crossings


class MaskTests(unittest.TestCase):
    def test_directions_and_denominators(self):
        a = [[1, 0, 0], [0, 1, 0]]
        b = [[0, 255, 0], [0, 255, 255]]
        result = mask_change(a, b)
        self.assertEqual(result, dict(gained=2, lost=1, changed=3,
                                      changed_fraction=0.5, iou=0.25))
        reverse = mask_change(b, a)
        self.assertEqual((reverse["gained"], reverse["lost"]), (1, 2))
        self.assertEqual(reverse["changed"], result["changed"])

    def test_empty_foreground_and_identical_masks(self):
        self.assertIsNone(mask_change([[0]], [[0]])["iou"])
        self.assertEqual(mask_change([[True]], [[1]])["iou"], 1)
        self.assertEqual(mask_change([[1, 0]], [[0, 1]])["changed"], 2)

    def test_quantiles_include_no_change(self):
        zero = np.zeros((2, 2), dtype=bool)
        pairs = [(zero, zero), (zero, ~zero)]
        self.assertEqual(mask_summary(pairs), dict(pairs=2, changed_pairs=1,
                                                   median_changed=2., p95_changed=3.8))

    def test_reject_bad_grids(self):
        for a in ([[0.3]], [[np.nan]], [[-1]], [[0, 1, 255]], [1], [[]]):
            with self.assertRaises(ValueError):
                mask_change(a, a)
        with self.assertRaises(ValueError):
            mask_change([[1]], [[1, 0]])
        with self.assertRaises(ValueError):
            mask_summary([])


class CrossingTests(unittest.TestCase):
    flat = [(0., 0., 0.), (3., 0., 0.), (0., 3., 0.)]
    upright = [(1., -1., -1.), (1., 3., -1.), (1., 1., 1.)]
    faces = [[0, 1, 2], [3, 4, 5]]

    def check_pair(self, other, **options):
        return regional_crossings(self.flat + other, self.faces, [1, 0], [0, 1], **options)

    def test_transverse_section(self):
        result = self.check_pair(self.upright)
        # x = 1, z = 0, with both intervals running from y = 0 to y = 2.
        self.assertEqual(result["pairs"], ((0, 1),))
        self.assertAlmostEqual(result["segment_length_m"], 2)
        self.assertAlmostEqual(result["affected_area_m2"], 8.5)

    def test_winding_and_translation(self):
        points = np.array(self.flat + self.upright) + [0.5, -2., 1.]
        r = regional_crossings(points, [[2, 1, 0], [3, 4, 5]], [0, 1], [1, 0])
        self.assertEqual(r["pairs"], ((1, 0),))
        self.assertAlmostEqual(r["segment_length_m"], 2)

    def test_separation_coplanarity_and_contact(self):
        for other in (self.flat, [(x, y, z + 2) for x, y, z in self.upright],
                      [(x, y + 2, z) for x, y, z in self.upright],
                      [(x, y + 2.5, z) for x, y, z in self.upright]):
            self.assertEqual(self.check_pair(other)["pair_count"], 0)
        r = regional_crossings(self.flat + [(0., 0., 1.)],
                               [[0, 1, 2], [0, 1, 3]], [1, 0], [0, 1])
        self.assertEqual(r["pair_count"], 0)

    def test_shared_vertex_can_have_a_crossing_beyond_it(self):
        for y, expected in [(1., 1), (-2., 0)]:
            points = self.flat + [(1., y, -1.), (1., y, 1.)]
            r = regional_crossings(points, [[0, 1, 2], [0, 3, 4]], [1, 0], [0, 1])
            self.assertEqual(r["pair_count"], expected)
            self.assertAlmostEqual(r["segment_length_m"], np.sqrt(2)*expected)

    def test_short_overlap_and_small_straddle(self):
        short = [(x, y + 2 - 5e-9, z) for x, y, z in self.upright]
        shallow = [(x, y, z*5e-9) for x, y, z in self.upright]
        for other in (short, shallow):
            self.assertEqual(self.check_pair(other)["pair_count"], 0)
            self.assertEqual(self.check_pair(other, tolerance_m=1e-9)["pair_count"], 1)

    def test_degenerate_and_repeated_affected_face(self):
        line = [(0., 0., z) for z in (-1., 0., 1.)]
        check = self.check_pair(line)
        self.assertEqual((check["degenerate_faces"], check["pair_count"]), (1, 0))
        points = self.flat + self.upright + [(2., y, z) for x, y, z in self.upright]
        r = regional_crossings(points, self.faces + [[6, 7, 8]],
                               [1, 0, 0], [0, 1, 1])
        self.assertEqual(r["pair_count"], 2)
        self.assertAlmostEqual(r["segment_length_m"], 3)
        self.assertAlmostEqual(r["affected_area_m2"], 12.5)

    def test_bad_face_inputs(self):
        points = self.flat + self.upright
        for f, a, b in ((self.faces, [1], [0, 1]), (self.faces, [1, 0], [1, 0]),
                        (self.faces, [0, 0], [1, 0]), ([[0, 1, -1]], [0], [1]),
                        ([[0, 1, 6]], [0], [1]), (np.array(self.faces, float), [1, 0], [0, 1])):
            with self.assertRaises(ValueError):
                regional_crossings(points, f, a, b)
        with self.assertRaises(ValueError):
            self.check_pair(self.upright, tolerance_m=0)
        with self.assertRaises(ValueError):
            self.check_pair([(0, np.inf, 0)]*3)


if __name__ == "__main__":
    unittest.main()
