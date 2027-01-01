"""Find a paper result and its evidence. Generate the local index directly from the endpoint map."""
import argparse
import json
from pathlib import Path
import sys
from evidence import ROOT, output_dir, validate


def records():
    source = json.loads((ROOT / "docs/endpoints.json").read_bytes())
    counts = {}
    for row in source["endpoints"]:
        display = row["display"]
        key = display.replace("Table ", "T").replace("Figure ", "F").replace("§", "S").replace(" sensitivity", "x")
        counts[key] = counts.get(key, 0) + 1
        tag = f"{key}-{counts[key]:02d}"
        analysis = source["analyses"][row["analysis_id"]]
        yield dict(id=tag, **row, design=analysis,
                   formula=source["scores"][row["score"]],
                   sample=source["populations"][row["population"]],
                   operations=source["operations"][analysis["operation_policy"]],
                   interval=source["uncertainty"][analysis["uncertainty"]],
                   files={k:source["sources"][k] for k in row["sources"]})


def heading(name):
    if name.startswith("Table "):
        return f"[{name}](../tables/Table_{int(name.split()[-1]):02}.csv)"
    return {"Figure 1":"[Figure 1](../figures/overview.svg)",
            "Figure 3":"[Figure 3](../figures/selectivity.svg)",
            "§6.1 sensitivity":"[§6.1 sensitivity](../supplement/S3_resampling.csv)"}.get(name, name)


def markdown():
    lines = ["# Find a result", "",
             "[Companion](../README.md) · [Supplement](supplement.md) · [Data dictionary](inputs.md) · [Protocol](protocol.md)", "",
             "For the January paper, use the [revised result index](../revised/docs/results.md). The [December display map](display_map.tsv) links the earlier [Table 1](../print/Table_01.csv), [Table 2](../print/Table_02.csv), [Figure 1](../print/routes.svg) and [Figure 3](../print/scoring.svg). See the [Figure 2 guide](../revised/docs/figure2.md) to check the illustration in the paper. Headings below use historical numbering. Each link opens the available evidence. Several quantities can share a printed row. Counts refer to the population or unit defined for each record.", "",
             "To inspect the formula, selection rule, exclusions and resampling design for an entry, substitute its ID below. Use `--json` for machine-readable output. The records come from the [endpoint map](endpoints.json).", "",
             "```sh", "python -B -S scripts/find_result.py T1-01", "```", "",
             "## Archived tables and figures", "",
             " · ".join(heading(f"Table {n}") for n in range(1, 8)), "",
             " · ".join([heading("Figure 1"), "[Figure 2 protocol](protocol.md)", heading("Figure 3"), "[Figure 4 methods](panel_metrics.md)"]), "",
             "## Supplementary tables", "",
             "[S1 · Within-family averaging](../supplement/S1_aggregation.csv) · [S2 · Operation effects](../supplement/S2_omission.csv) · [S3 · Resampling](../supplement/S3_resampling.csv)", "",
             "The two [fixed-ensemble prediction standard deviations](../provenance/ensemble_dispersion.csv) describe the distribution of predictions across people. See [the supplement](supplement.md) for the calculation. The omission experiment uses a different measure of dispersion (S6.1-14).", "",
             "## Evidence by historical location"]
    last = None
    for row in records():
        if row["display"] != last:
            last = row["display"]
            lines.extend(["", "### " + heading(last), "",
                          "| ID | Current destination | Quantity | n | Source and selection |",
                          "|---|---|---|---:|---|"])
        n = row["sample"]["n"] or "—"
        label = row["row"].replace("_"," ").replace("<", "&lt;")
        metric = row["score"].replace("_", " ")
        sources = ", ".join(f"[{Path(v).name}](../{v})" for v in row["files"].values())
        detail = row.get("select", "").replace("|", "\\|").replace("<", "&lt;")
        if detail:
            sources += " · " + detail
        if row["coverage"] != "included":
            scope = "Partial" if sources else "Protocol only"
            sources += (" · " if sources else "") + f"**{scope}**. " + row["outside_package"]
        lines.append(f"| `{row['id']}` | {row['current']} | {label} · {metric} | {n} | {sources} |")
    return "\n".join(lines) + "\n"


def check_index():
    text = markdown()
    if text.encode("utf-8") != (ROOT / "docs/results.md").read_bytes():
        raise ValueError("Result index differs from the endpoint map.")
    items = list(records())
    if len(items) != 136 or len({x["id"] for x in items}) != 136:
        raise ValueError("Incomplete or duplicate entries in the index.")


def show(row):
    d, f, u, p = (row[key] for key in ("design","formula","interval","sample"))
    print(row["id"], "Archive", row["display"], row["row"], sep="  ")
    print("Current destination", row["current"])
    print(d["contrast"], "·", f["formula"], "·", f["units"])
    print("Population", p["n"] if p["n"] is not None else "unspecified", "·", p["eligibility_and_exclusions"])
    print(d["averaging_order"], d["seed_policy"])
    print(row["operations"])
    print("Uncertainty", u["unit"], "·", d["status"])
    if u["draws"]:
        print(u["rng"], "stream", u["stream"], "draws", u["draws"], u["quantile_method"], u["quantiles"], u["order"])
    print("Evidence", row["coverage"], "·", row.get("select", "See protocol"))
    for file in row["files"].values():
        print("  " + file)
    if "outside_package" in row:
        print("Outside package", row["outside_package"])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("query", nargs="?", help="ID, location or search phrase, such as T1-01 or 'Table 5'")
    p.add_argument("--json", action="store_true", help="Write complete matching records as JSON")
    p.add_argument("--build-index", type=Path, help="Write results.md to a new or empty external directory")
    a = p.parse_args()
    validate()
    if a.build_index is not None:
        folder = output_dir(a.build_index)
        folder.mkdir(exist_ok=True, parents=True)
        with (folder / "results.md").open("xb") as f:
            f.write(markdown().encode("utf-8"))
    else:
        check_index()
        rows = list(records())
        if a.query:
            q = a.query.strip().casefold()
            exact = [r for r in rows if q in (r["id"].casefold(), r["display"].casefold())]
            if q.startswith("print "):
                name = q[6:].strip()
                exact = [r for r in rows if name in r["current"].casefold()]
            rows = exact or [r for r in rows if q in " ".join(r[k] for k in ("row","analysis_id","score","population")).casefold()]
        if not rows:
            p.error("No matching record. See docs/results.md for IDs.")
        if a.json:
            print(json.dumps(rows, indent=2, ensure_ascii=True))
        else:
            if hasattr(sys.stdout, "reconfigure"):
                sys.stdout.reconfigure(encoding="utf-8")
            for r in rows:
                show(r)
                print()
