"""Validate display coverage, stream assignments and the separate sensitivity summaries."""
import json
from math import isfinite

from evidence import AGG, ROOT, one, read
from reproduce_tables import REPLICATION, signed_limit


def check_protocols(revision):
    cfg = json.loads((ROOT / "configs" / (REPLICATION.name + ".json")).read_bytes())
    data = json.loads((ROOT / "docs/endpoints.json").read_bytes())
    assert data["ordered_training_seeds"] == cfg["seed_order"]
    assert data["operation_order"] == [m["operation"] for m in cfg["mappings"]]
    assert revision["archive_display_scope"] == {
        "tables": list(range(1, 8)), "figures": {"1": "overview.svg", "3": "selectivity.svg"}
    }
    assert revision["status"] == "Reader materials, no independent release number assigned"
    assert revision["version_scope"] == "Software baseline only"
    software, paper = (ROOT / "CITATION.cff").read_text("utf8").split("preferred-citation:")
    assert "Code and aggregate results for " + revision["title"] in software
    assert revision["title"] in paper and revision["paper_repository"] in software
    assert revision["version"] == "0.5.4" and "v0.5.4" in software
    assert revision["methods_version"] == "0.4.1"
    assert revision["paper_authors"] == ["Vasileios Nikolaou", "Daqing Chen", "Perry Xiao"]
    assert revision["baseline_credit"] == ["Vasileios Nikolaou", "Daqing Chen", "Perry Xiao"]
    assert software.count("family-names:") == len(revision["baseline_credit"])
    software_entries = software.split("  - family-names: ")[1:]
    for name, oid, entry in zip(revision["baseline_credit"], revision["paper_orcids"], software_entries, strict=True):
        given, family = name.split()
        assert entry.startswith(f"{family}\n    given-names: {given}\n")
        assert 'affiliation: "London South Bank University"' in entry
        assert f'orcid: "https://orcid.org/{oid}"' in entry
    assert "\ntype: software\n" in software
    assert "\n  type: unpublished\n" in paper and "\n  year: 2026\n" in paper

    assert not any(x.startswith(("commit:", "version:")) for x in software.splitlines())
    assert not any(k.endswith("_commit") for k in revision)
    orcids = ["0009-0004-9436-2789", "0000-0003-0030-1199", "0000-0002-9036-3061"]
    authors = paper.split("    - family-names: ")[1:]
    assert len(authors) == paper.count("family-names:") == len(revision["paper_authors"])
    assert 'email: "nikolaov@lsbu.ac.uk"' in authors[0]
    bib_names = []
    readme_names = []
    for name, orcid, entry in zip(revision["paper_authors"], orcids, authors, strict=True):
        given, family = name.split()
        assert entry.startswith(f"{family}\n      given-names: {given}\n")
        assert 'affiliation: "London South Bank University"' in entry
        assert f'orcid: "https://orcid.org/{orcid}"' in entry
        bib_names.append(f"{family}, {given}")
        readme_names.append(f"**[{name}](https://orcid.org/{orcid})**")
    assert "author = {" + " and ".join(bib_names) + "}" in (ROOT / "SomatoConsistency.bib").read_text("utf8")
    assert ", ".join(readme_names) in (ROOT / "README.md").read_text("utf8")

    assert revision["paper_orcids"] == orcids and revision["correspondence"] == "nikolaov@lsbu.ac.uk"
    bib = (ROOT / "SomatoConsistency.bib").read_text("utf8")
    assert bib.startswith("@unpublished{") and "year = {2026}" in bib
    assert " and ".join(orcids) in bib and revision["correspondence"] in bib
    assert revision["correspondence"] in (ROOT / "README.md").read_text("utf8")
    assert revision["title"].replace("SomatoConsistency", "{SomatoConsistency}") in bib
    for f in data["sources"].values():
        path = ROOT / f
        assert path.is_file() and path.resolve().is_relative_to(ROOT)
    rows = data["endpoints"]
    for r in rows:
        assert r["population"] in data["populations"] and r["score"] in data["scores"]
        assert r.get("sources") or r.get("outside_package")
        assert set(r.get("sources", ())) <= data["sources"].keys()
        a = data["analyses"][r["analysis_id"]]
        assert a["operation_policy"] in data["operations"] and a["boundary"] in data["boundaries"]
        assert a["uncertainty"] in data["uncertainty"]
        assert a["status"] and a["contrast"] and a["seed_policy"] and a["averaging_order"]
    for i in range(1, 8):
        csv_rows = read(ROOT / "tables" / f"Table_{i:02}.csv")
        labels = {next(iter(r.values())) if i != 5 else " / ".join(list(r.values())[:3]) for r in csv_rows}
        mapped = [r for r in rows if r["display"] == f"Table {i}"]
        assert len(labels) == len(csv_rows) and labels == {r["row"] for r in mapped}
        assert all(r["sources"] for r in mapped)
    assert {r["display"] for r in rows if r["display"].startswith("Figure")} == {
        "Figure 1", "Figure 2", "Figure 3", "Figure 4"
    }
    assert {(r["population"], r["score"]) for r in rows if r["display"] == "Figure 3"} == {
        (p, s) for p in ("joint", "subset") for s in ("shift", "magnitude")
    }
    streams = {
        "matched": 2026110111, "reference300": 2026110111, "reference294": 2026121201,
        "omission": 2026121201, "waist": 2026121201, "extension": 2026121201,
        "subgroup": 2026121202, "fixed": 2026121203, "repair": 2026121001,
        "surface": 2026121003, "external": 2026121004, "pairs": 20261023,
    }
    assert set(data["uncertainty"]) == set(streams) | {"none"}
    for k, stream in streams.items():
        design = data["uncertainty"][k]
        assert design["stream"] == stream and design["rng"] == "NumPy PCG64"
        assert design["quantiles"] == [0.025, 0.975] and design["quantile_method"] == "linear"
        assert design["draws"] == {"pairs": 1000, "extension": [50000, 500000]}.get(k, 5000)
    assert len(rows) == 136 and len(data["analyses"]) == 41
    for r in rows:
        expected = "protocol_only" if not r["sources"] else ("partial" if r.get("outside_package") else "included")
        assert r["coverage"] == expected
    assert [sum(r["coverage"] == key for r in rows) for key in ("included","partial","protocol_only")] == [113,10,13]
    check_bounds()
    print(f"Checked {len(rows)} endpoint records and eight retrospective summaries.")


def check_bounds():
    for x, expected in [(0.00013, "≈0.000"), (-0.00014, "≈0.000"), (0, "0.000"),
                        (-0.0, "0.000"), (0.00073, "+0.001"), (-0.00073, "−0.001")]:
        assert signed_limit(x) == expected
    table = read(ROOT / "tables/Table_05.csv")
    raw = read(REPLICATION / "main_outcomes.csv")
    for people, roster, bound, expected in [
        ("300", "all", "positive", "+0.059 [≈0.000, +0.118]"),
        ("283", "I4", "negative", "+0.063 [≈0.000, +0.122]"),
    ]:
        assert one(raw, group="pooled", roster=roster, endpoint="original_MAE")["lo_direction"] == bound
        r = one(table, Seeds="All 10", Endpoint="Original MAE", People=people)
        assert r["M2 − M1 [95% interval]"] == expected
    extension = read(AGG / "omission_sensitivity.csv")
    assert len(extension) == 8
    for n in ("50000", "500000"):
        for endpoint in ("original_MAE_all", "original_MAE_I4", "excluded_shift_I4", "reduction_pct"):
            r = one(extension, draws=n, endpoint=endpoint)
            assert r["people"] == ("300" if endpoint.endswith("_all") else "283")
            assert r["units"] == ("%" if endpoint == "reduction_pct" else "pp")
            assert r["stream"] == "2026121201" and r["paired_seeds"] == "10"
            assert r["bit_generator"] == "PCG64" and r["quantiles"] == "linear 0.025 0.975"
            assert r["status"] == "retrospective extension, verified prefix"
            assert r["interval"] == "pointwise 95% unadjusted"
            lo, hi = float(r["low"]), float(r["high"])
            assert isfinite(lo) and isfinite(hi) and lo < hi
            assert 0 <= int(r["nonpositive"]) <= int(n)
    def limits(endpoint):
        r = one(extension, endpoint=endpoint, draws="500000")
        return float(r["low"]), float(r["high"])
    assert signed_limit(limits("original_MAE_all")[0]) == "−0.002"
    assert signed_limit(limits("original_MAE_I4")[0]) == "+0.002"
    assert limits("excluded_shift_I4")[1] < 0
    assert [f"{x:.1f}" for x in limits("reduction_pct")] == ["24.4", "29.0"]
