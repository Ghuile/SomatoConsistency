"""Standalone tests. All values are invented here or in reanalyse.example()."""

import contextlib
import csv
import io
import tempfile
import unittest
from pathlib import Path

import numpy as np

import reanalyse as r


def one(rows, group, population, endpoint, reference="M1"):
    result, = [x for x in rows if (x["group"], x["population"], x["endpoint"], x["reference"])
               == (group, population, endpoint, reference)]
    return result


class ReanalysisTests(unittest.TestCase):
    def setUp(self):
        self.data = r.example()
        self.people = r.roster(self.data["people"])

    def matched(self):
        return list(r.matched(self.people, self.data["matched"], 41, self.data["direct"]))

    def omission(self):
        return list(r.omission(self.people, self.data["omission"], 41))

    def test_person_weighting_and_family_policy(self):
        out = self.matched()
        row = one(out, "matched", "families", "range")
        self.assertEqual((row["people"], row["reference_mean"], row["effect"]), (3, 6, -3))
        self.assertEqual(one(out, "matched", "all", "original_mae")["people"], 4)
        self.assertEqual(one(out, "matched", "families", "range", "M0")["reference_mean"], 9)
        # Two members and five members each give one family mean.
        x = [np.array([0., 4.])[:, None, None], np.full((5, 1, 1), -3.)]
        m = r.family_scores(x, np.array([1., 0.]))
        self.assertAlmostEqual(m["member_mae"].mean(), 2.5)
        self.assertAlmostEqual(m["centre_mae"].mean(), 2.)
        np.testing.assert_allclose(m["centre_mse"] + m["variance"], m["member_mse"])

    def test_fixed_average_precedes_scoring(self):
        out = self.matched()
        self.assertAlmostEqual(one(out, "matched", "all", "original_mae")["reference_mean"], 5/3)
        self.assertEqual(one(out, "fixed", "all", "original_mae")["reference_mean"], 1.5)
        self.assertEqual(one(out, "fixed", "all", "original_mae", "direct")["effect"], 2.5)

    def test_omission_masks_and_repaired_anchor(self):
        out = self.omission()
        def get(k):
            return one(out, "all10", "complete", k)
        self.assertEqual(get("omitted_shift")["reference_mean"], 4.75)
        self.assertEqual(get("represented_shift")["reference_mean"], 3.75)
        self.assertEqual(get("extra_shift")["reference_mean"], 1)
        self.assertEqual(get("extra_shift")["effect"], 0)
        self.assertAlmostEqual(get("shift_reduction")["effect"], 100*(1-2.875/4.75))
        self.assertEqual(get("omitted_shift")["people"], 2)
        self.assertEqual(one(out, "all10", "all", "original_mae")["people"], 4)
        # Equal weight for a partial family with one shift of 11.
        available = one(out, "all10", "available", "omitted_shift")
        self.assertEqual(available["people"], 3)
        self.assertAlmostEqual(available["reference_mean"], (3.5+6+11)/3)

    def test_rows_can_be_permuted(self):
        expected = self.matched(), self.omission()
        for rows in self.data.values():
            rows.reverse()
        self.people = r.roster(self.data["people"])
        self.assertEqual(expected, (self.matched(), self.omission()))

    def test_crossed_indices_and_chunk_boundaries(self):
        values = np.arange(60.).reshape((5, 3, 4))**2
        rng = np.random.Generator(np.random.PCG64(31))
        expected = []
        for _ in range(37):
            people = rng.integers(5, size=5)
            fits = rng.integers(3, size=3)
            expected.append(values[people][:, fits].mean((0, 1)))
        for block in (1, 11, 90):
            np.testing.assert_allclose(r.resample(values, 31, 37, chunk=block), expected)

    def test_fixed_draws_people_only(self):
        values = np.arange(10.).reshape((5, 1, 2))
        rng = np.random.Generator(np.random.PCG64(43))
        expected = values[rng.integers(5, size=(17, 5)), 0].mean(1)
        np.testing.assert_allclose(r.resample(values, 43, 17, fixed=True, chunk=3), expected)

    def test_unchanged_and_reversed_methods(self):
        for row in self.data["matched"]:
            row["M2"] = row["M1"]
        zero = one(self.matched(), "matched", "all", "original_mae")
        self.assertEqual((zero["effect"], zero["lower"], zero["upper"]), (0, 0, 0))
        a = one(self.omission(), "all10", "complete", "omitted_shift")
        for row in self.data["omission"]:
            row["M2"], row["M1"] = row["M1"], row["M2"]
        b = one(self.omission(), "all10", "complete", "omitted_shift")
        np.testing.assert_allclose([a["effect"], a["lower"], a["upper"]],
                                   [-b["effect"], -b["upper"], -b["lower"]])

    def test_missing_duplicate_and_unknown_keys(self):
        for kind in ("matched", "omission", "direct"):
            rows = self.data[kind]
            with self.assertRaisesRegex(ValueError, "Missing required"):
                r.indexed(rows[1:], self.people, kind)
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                r.indexed(rows + [rows[0]], self.people, kind)
            with self.assertRaisesRegex(ValueError, "Unknown"):
                r.indexed([{**rows[0], "seed": "other"}], self.people, kind)
        for field in ("candidate", "omitted", "person"):
            row = {**self.data["omission"][0], field: "unknown"}
            with self.assertRaisesRegex(ValueError, "Unknown"):
                r.indexed([row], self.people, "omission")

    def test_malformed_roster_and_nonfinite(self):
        first = self.data["people"][0]
        for rows in ([first, first], [{**first, "anchor": ""}],
                     [{**first, r.OPERATIONS[0]: r.ORIGINAL}],
                     [{**first, "target": "nan"}], [{**first, "target": -1}]):
            with self.assertRaises(ValueError):
                r.roster(rows)
        self.data["matched"][0]["M2"] = "inf"
        with self.assertRaisesRegex(ValueError, "Non-finite"):
            self.matched()

    def test_zero_denominator(self):
        with self.assertRaisesRegex(ValueError, "zero reference"):
            r.percentage(np.array([2., 0.]), np.array([1., 1.]))

    def test_csv_round_trip_and_rejection(self):
        with tempfile.TemporaryDirectory() as temp:
            directory = Path(temp) / "inputs"
            r.write_example(directory)
            with self.assertRaises(FileExistsError):
                r.write_example(directory)
            for mode in ("matched", "omission"):
                with contextlib.redirect_stdout(io.StringIO()) as output:
                    r.run([mode, str(directory), "--draws", "41"])
                rows = list(csv.DictReader(io.StringIO(output.getvalue())))
                self.assertTrue(rows)
                self.assertNotIn("person", rows[0])
                self.assertNotIn("toy", output.getvalue())
            path = directory / "matched.csv"
            for text in ("person,person,seed,candidate,M1,M2\n",
                         "person,seed,candidate,M1,M2\nx,1,a,1\n"):
                path.write_text(text, encoding="utf-8")
                with self.assertRaises(ValueError):
                    list(r.records(directory, "matched"))


if __name__ == "__main__":
    unittest.main()
