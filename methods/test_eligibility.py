"""Offline eligibility checks. All observations below are invented."""

from contextlib import redirect_stdout
import io
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

import eligibility as e


def example(n=2):
    """Artificial column-oriented input with all rows initially eligible."""
    data = {}
    for component, fields in e.NEEDED.items():
        data[component] = {field: [1.0] * n for field in fields}
        data[component]["SEQN"] = list(range(1, n + 1))
    data["DEMO"].update(RIDAGEYR=[30.0] * n, SDDSRVYR=[7.0] * n)
    for flag in e.TISSUE:
        data["DXX"][flag] = [0.0] * n
    return data


def summary(tables):
    return e.cycle_counts(e.CYCLES[0], tables, set())


class Eligibility(unittest.TestCase):
    def test_boundaries_and_first_failure(self):
        t = example(8)
        t["DEMO"]["RIDAGEYR"] = [19, 60, 20, 59, 21, 22, 23, 24]
        t["DXX"]["DXDTOPF"] = [None, None, 0, 100, None, 101, 1, 1]
        t["DXX"]["DXATRTV"][6] = None
        t["BMX"]["BMXHT"][7] = 0
        self.assertEqual(summary(t), ("2011-2012", "development", 8, 6, 4, 3, 5, 2, 2, 2, 1, 1))

    def test_zero_flags_are_valid_missing_flags_are_not(self):
        for name in e.TISSUE:
            t = example(3)
            t["DXX"][name] = [0, 1, float("nan")]
            self.assertEqual(summary(t)[5:8], (1, 3, 1))
        t = example()
        t["DXX"]["DXAEXSTS"] = [2, None]
        self.assertEqual(summary(t)[5:8], (0, 2, 0))

    def test_anthropometry_and_optional_comments(self):
        for name in e.MEASURES:
            t = example(5)
            t["BMX"][name] = [1, None, 0, -1, float("inf")]
            self.assertEqual(summary(t)[6:8], (1, 1))
        for name in e.COMMENTS:
            t = example(4)
            t["BMX"][name] = [None, 0, float("nan"), 1]
            self.assertEqual(summary(t)[6:8], (3, 3))
        t = example()
        t["BMX"]["BMDSTATS"] = [2, None]
        self.assertEqual(summary(t)[6:8], (0, 0))

    def test_linkage_is_by_key_not_position(self):
        t = example(3)
        t["DEMO"]["RIDAGEYR"][0] = 10
        t["BMX"]["SEQN"] = [3, 2, 1]
        t["BMX"]["BMXWT"][0] = 0
        t["DXX"] = {k: v[:2] for k, v in t["DXX"].items()}
        t["DXXAG"]["SEQN"] = [1]  # Missing optional matches do not exclude people.
        self.assertEqual(summary(t)[2:8], (3, 2, 1, 1, 1, 1))

    def test_invalid_and_unlinked_keys(self):
        for component in e.NEEDED:
            for keys in ([1, None], [1, 1], [1, 1.5]):
                t = example()
                t[component]["SEQN"] = keys
                with self.assertRaises(ValueError):
                    summary(t)
        t = example()
        t["DXXAG"]["SEQN"] = [1, 3]
        with self.assertRaises(ValueError):
            summary(t)

    def test_cycle_and_survivor_guards(self):
        for field in ("SDDSRVYR", "RIAGENDR"):
            t = example()
            t["DEMO"][field][0] = None
            with self.assertRaises(ValueError):
                summary(t)
        t = example()
        t["DEMO"]["RIAGENDR"] = [1, 2]
        e.cycle_counts(e.CYCLES[0], t, set())
        with self.assertRaises(ValueError):
            e.cycle_counts(e.CYCLES[0], t, {1})

    def test_parser_diagnostics_do_not_echo_input(self):
        reader = Mock(side_effect=RuntimeError("example raw value"))
        with self.assertRaisesRegex(ValueError, "^Cannot decode the expected DXX XPT fields[.]$"):
            e.read_component(Path("DXX_G.xpt"), "DXX", reader)

    def test_reader_requires_the_expected_numeric_schema(self):
        for fields in (["SEQN", "DXAEXSTS"], [*e.NEEDED["DXX"], "DXAEXTRATV"],
                       [*e.NEEDED["DXX"], "RIDAGEYR"]):
            meta = SimpleNamespace(column_names=fields,
                                   readstat_variable_types=dict.fromkeys(fields, "double"))
            reader = Mock(return_value=(None, meta))
            with self.assertRaises(ValueError):
                e.read_component(Path("DXX_G.xpt"), "DXX", reader)
            reader.assert_called_once()

    def test_file_names_and_output_safety(self):
        with tempfile.TemporaryDirectory() as folder:
            work = Path(folder)
            raw = work / "survey"
            raw.mkdir()
            (raw / "DEMO_G.XPT").touch()
            self.assertEqual(e.component_path(raw, "2011-2012", "G", "DEMO").name, "DEMO_G.XPT")
            (raw / "2011-2012_DEMO_G.xpt").touch()
            with self.assertRaises(ValueError):
                e.component_path(raw, "2011-2012", "G", "DEMO")
            rows = [summary(example())]
            destination = raw / ".." / "new" / "output.csv"
            with self.assertRaises(ValueError):
                e.report(rows, raw, destination, check=True)
            self.assertFalse(destination.exists())
            for invalid in (raw / "error.csv", e.ROOT / "error.csv", work / "error.txt"):
                with self.assertRaises(ValueError):
                    e.report(rows, raw, invalid)
            e.report(rows, raw, destination)
            with self.assertRaises(FileExistsError):
                e.report([], raw, destination)
            text = io.StringIO()
            with redirect_stdout(text):
                e.report(rows, raw)
            self.assertEqual(destination.read_text(encoding="utf-8"), text.getvalue())
            self.assertNotIn("SEQN", text.getvalue())
            self.assertEqual(len(text.getvalue().splitlines()), 2)


if __name__ == "__main__":
    unittest.main()
