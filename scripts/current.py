"""Check current print sources separately from archived display numbers."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
from xml.etree import ElementTree as ET
from evidence import ROOT, digest, one, read
from reproduce_tables import REPLICATION, REVIEW
from print_displays import build

PRINT = {"Table_01.csv", "Table_02.csv", "routes.svg", "scoring.svg"}
SCOPE = {"Table 1": "print/Table_01.csv", "Table 2": "print/Table_02.csv",
         "Figure 1": "print/routes.svg", "Figure 3": "print/scoring.svg",
         "Figure 2": "Excluded diagnostic panel", "Nomenclature": "Manuscript only"}

def check(condition, why):
    if not condition:
        raise ValueError(why)

def load_map():
    with (ROOT / "docs/display_map.tsv").open(encoding="utf8", newline="") as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    check(len(rows) == 14 and all(all(x.values()) for x in rows), "Display coverage")
    index = {x["id"]:x for x in rows}
    check(set(index) == {f"T{i}" for i in range(1,8)} | {f"F{i}" for i in range(1,5)}
          | {"N_TERMS","N_SCORE","N_OMIT"}, "Missing display")
    for key, label in zip(("T1","N_OMIT","F1","N_SCORE","F2","N_TERMS"), SCOPE, strict=True):
        check(index[key]["current"] == label and index[key]["output"] == SCOPE[label], key)
    check(index["N_SCORE"]["keys"].split() == ["T1-02","T1-03","T1-04","T1-05"], "Scoring rows")
    check(index["N_OMIT"]["keys"].split() == ["T5-07","S6.1-02","S6.1-03"], "Omission rows")
    check(index["T7"]["current"] == "Archive only", "External surfaces are archival")
    return index

def check_records(rows):
    index = load_map()
    keys = {r["id"] for r in rows}
    for k,row in index.items():
        refs = row["keys"].split()
        if k == "N_TERMS":
            check(refs == ["editorial"], k)
        else:
            check(set(refs) <= keys and len(set(refs)) == len(refs), "Unknown or duplicate row " + k)
            if k.startswith(("T","F")):
                check(set(refs) == {x for x in keys if x.startswith(k+"-")}, k)
    for row in rows:
        if row["id"].startswith(("T7-","S7.3-")):
            check(row["current"] == "Archive only", "Geometry scope")
        check(row["current"] and row["coverage"] in {"included","partial","protocol_only"}, row["id"])
    by_key = {r["id"]: r for r in rows}
    for key, where, n in [("S5.1-01", "§5 M0 original MAE and M1 minus M0", 300),
                          ("S5.1-05", "§5 range on five-member families", 283)]:
        check(by_key[key]["current"] == where and int(by_key[key]["sample"]["n"]) == n, key+" destination")
    r = one(read(REVIEW / "exposure_control.csv"), roster="all_accuracy", people="300",
            endpoint="original_abs_error_bf_pp", contrast="M1 minus M0_exposure")
    check([r[k] for k in ("reference_mean", "treatment_mean", "estimate", "low", "high")]
          == ["2.877", "2.856", "-0.021", "-0.096", "0.051"], "S5.1-01 estimate")
    r = one(read(REVIEW / "overall.csv"), roster="five_member_families", n="283",
            endpoint="range_bf_pp", inference="crossed_people_seeds")
    check([r[k] for k in ("delta", "low", "high")]
          == ["-2.198", "-2.451", "-1.984"], "S5.1-05 estimate")
    spectrum = read(ROOT / "provenance/ensemble_dispersion.csv")
    article = (ROOT / "docs/supplement.md").read_text("utf8")
    check(len(spectrum) == 2, "Two fixed-ensemble dispersion estimates required")
    for model, sd in (("M1","7.722"), ("M2","7.709")):
        summary = one(spectrum, model=model, people="300", seed_1="1729",
                      seed_2="2718", seed_3="3141", ddof="0")
        check(summary["original_prediction_sd_bf_pp"] == sd and f"{sd} pp for {model}" in article,
              "Fixed-ensemble population SD for " + model)
    check("61 acquired new crossing face pairs in at least one direction" in article,
          "Joint diagnostic summary")
    print("Checked the two saved population SDs. Individual predictions are excluded.")
    for name,s in [("docs/display_map.tsv","37e9e504f7d6de491cc0c0891e35816d4cc51de85b138201a77176960b6ed7a1"),("docs/endpoints.json","687a4196ee7184bdefe613d9a25fd1c229438b2bbbe2d4b4a3421883fdaa1960"),
                   ("provenance/inputs.json","c2d181e4089903124165fbed4dfaceb5b730c49990ab65e2771ef863bba80252")]:
        check(digest(ROOT/name) == s, "Unexpected change to "+name)

def rebuild(out):
    dest = out / "print"
    dest.mkdir()
    generated = build((out/"tables/Table_01.csv").read_bytes(), (REPLICATION/"levels.csv").read_bytes())
    check(set(generated) == PRINT, "Print files")
    revision = json.loads((ROOT/"provenance/revision.json").read_bytes())
    check(revision["display_scope"] == SCOPE, "Current display scope")
    check({k:sha256(b).hexdigest() for k,b in generated.items()} == revision["print_sha256"], "Print hashes")
    for name, data in generated.items():
        with (dest/name).open("xb") as stream:
            stream.write(data)
    levels = read(REPLICATION / "levels.csv")
    table = read(dest / "Table_02.csv")
    for row, key, point, lo, hi in zip(table, ("excluded_shift","seen_shift","excluded_minus_seen"),
            ("-0.604","-0.614","0.010"), ("-0.680","-0.668","-0.040"),
            ("-0.532","-0.563","0.061"), strict=True):
        source = one(levels, participants="283", endpoint=key)
        check([source[v] for v in ("delta","lo","hi")]==[point,lo,hi], key)
        check([source[v] for v in ("M1","M2")]==[row["M1"],row["M2"]], key)
        actual = re.findall(r"[+-]\d+\.\d+", list(row.values())[-1].replace("−","-"))
        check(actual==[f"{float(v):+.3f}" for v in (point,lo,hi)], key)
    overall = read(REVIEW/"overall.csv")
    chart = list(ET.parse(dest / "scoring.svg").getroot())
    labels = [x for x in chart if x.tag.endswith("text")]
    ticks = {float(x.text.replace("−","-")): float(x.get("x")) for x in labels if re.fullmatch(r"0|[+−]0\.[12]", x.text)}
    scale = (ticks[0.2]-ticks[-0.2])/0.4
    check(scale>0 and all(abs(x-scale*q-ticks[0])<1e-7 for q,x in ticks.items()), "Axis")
    bars = [x for x in chart if x.tag.endswith("line") and x.get("y1")==x.get("y2") and float(x.get("stroke-width"))>1]
    points = [x for x in chart if x.tag.endswith("polygon")]
    for bar,dot,key,n,expected in zip(bars,points,("original_abs_error","original_abs_error","family_mae","centre_mae"),
                                        ("300","294","294","294"),("0.092","0.091","-0.153","0.045"),strict=True):
        r=one(overall, endpoint=key+"_bf_pp",n=n,inference="crossed_people_seeds",roster="all_accuracy" if n=="300" else "eligible_families")
        check(r["delta"] == expected, key)
        vertices=[tuple(map(float,p.split(","))) for p in dot.get("points").split()]
        y=float(bar.get("y1"))
        check(sum(v[1] for v in vertices)/4==y and len(vertices)==4,key)
        for x,k in [(sum(v[0] for v in vertices)/4,"delta"),(float(bar.get("x1")),"low"),(float(bar.get("x2")),"high")]:
            check(abs((x-ticks[0])/scale-float(r[k])) < 1e-6, key+" "+k)
        check(any(t.text==f"{float(expected):+.3f}".replace("-","−") and abs(float(t.get("y"))-y)<5 for t in labels),key)
    check("Both routes used DXA labels from 1,000 participants." in generated["routes.svg"].decode(), "Training label")
    check(len(read(dest / "Table_01.csv")) == 8 and len(table)==3, "Print row counts")
    print("Verified both print tables, routes and all four MAE points with eight limits. Figure 2 is excluded.")
