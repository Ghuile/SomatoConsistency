"""Shared checks for evidence and supplementary tables. Standard library only."""
from pathlib import Path
import csv
import json
from statistics import mean
from evidence import ROOT, RESULTS, EV, AGG, DIRECTION, read, one, digest, output_dir
from reproduce_tables import REPLICATION as OM, REVIEW as MATCH, WAIST


def accurate(value, expected, places=3):
    if abs(float(value) - expected) > 1.51 * 10 ** (-places):
        raise ValueError(f"Mismatch after rounding: {value} and {expected}")


def check_evidence():
    cfg = json.loads((ROOT / "configs" / (OM.name + ".json")).read_bytes())
    sel = json.loads((OM / "seed_selection.json").read_bytes())
    ops = [o["operation"] for o in cfg["mappings"]]
    seeds = sel["ordered"]
    assert sel["original"] + sel["additional"] == seeds == cfg["seed_order"]
    assert len(set(seeds)) == 10 and seeds[:3] == [1729, 2718, 3141] and len(set(ops)) == 4
    cohort = read(AGG / "eligibility.csv")
    expected = json.loads((ROOT / "provenance/cohort_expected.json").read_bytes())
    assert [int(c["qualified"]) for c in cohort] == [2533, 2912, 2576, 1932]
    assert sum(int(c["qualified"]) for c in cohort) == expected["membership"]["qualified"]["n"] == 9953
    assert sum(int(c["source_participants"]) for c in cohort) == 39156
    for c in cohort:
        counts = [int(c[k]) for k in ("source_participants", "eligible_age", "observed_DXA", "valid_DXA", "qualified")]
        excluded = [int(c["excluded_" + k]) for k in ("age", "target", "scan", "anthropometry")]
        assert [a - b for a, b in zip(counts, counts[1:])] == excluded and min(excluded) >= 0
    passes = read(EV / "training_passes.csv")
    assert len(passes) == 66 and sum(int(r["eligible_batches"]) for r in passes) == 2111
    for s in seeds[:3]:
        for epoch in range(1, 23):
            r = one(passes, seed=str(s), pass_number=str(epoch))
            assert [int(r[k]) for k in ("scheduled_people", "batches", "last_size")] == [1000, 32, 8]
    runs = read(OM / "runs.csv")
    assert len(runs) == 80 and sum(int(r["updates"]) for r in runs) == 56320
    assert [[r["omitted"], int(r["seed"]), r["method"]] for r in runs] == cfg["order"]
    assert [(r["seed"], r["omitted"], r["method"]) for r in runs if int(r["retries"])] == [("3141", ops[0], "M2")]
    uses = read(OM / "exposures.csv")
    assert len(uses) == 160
    for fold in ops:
        for seed in seeds:
            twins = [one(runs, omitted=fold, seed=str(seed), method=k) for k in ("M1", "M2")]
            for fit in twins:
                assert (fit["passes"], fit["updates"], fit["nonfinite"], fit["skipped"], fit["pair_verified"]) == ("22", "704", "0", "0", "True")
                assert (fit["source"], fit["status"]) == (("historical", "reused") if seed in seeds[:3] else ("additional", "completed"))
            assert twins[0]["active_batches"] == twins[1]["active_batches"]
            for op in ops:
                e = one(uses, seed=str(seed), omitted=fold, operation=op)
                assert e["status"] in ("excluded", "represented") and int(e["uses_per_method"]) >= 0
                assert (op == fold) == (e["status"] == "excluded") == (int(e["uses_per_method"]) == 0)
    check = read(OM / "directions.csv")
    assert one(check, endpoint="omitted_shift")["lower"] == "40"
    assert one(check, endpoint="original_MAE")["higher"] == "37"
    for r in check:
        assert int(r["lower"]) + int(r["higher"]) == int(r["comparisons"]) == 40
    slots, = read(MATCH / "slots.csv")
    cover = read(MATCH / "availability.csv")
    for k in ("intended", "four_operations", "any_family", "complete_repair"):
        assert sum(int(x[k]) for x in cover) == int(slots[k])
    assert 4*int(slots["intended"]) == int(slots["evaluated_operations"]) + int(slots["missing_operations"])
    assert (int(slots["evaluated_operations"]), int(slots["four_operations"])) == (1161, 283)
    assert sum(int(r["n"]) for r in read(EV / "model_space_comparisons.csv")) == 3*(24+9)
    waist, = read(WAIST / "coverage.csv")
    assert [int(waist[k]) for k in ("attempted","geometry","R_visible","R_nonincreasing")] == [294,289,282,65]
    rows = read(MATCH / "selection.csv")
    a, b = (one(rows, pass_number=x) for x in ("16", "22"))
    assert float(a["M1_MAE"]) < float(a["M2_MAE"]) and float(b["M1_MAE"]) > float(b["M2_MAE"])
    methods = json.loads((ROOT / "provenance/methods.json").read_bytes())
    for key, file in (("metrics_sha256", "sc_reanalysis01_metrics.py"), ("paired_sha256", "paired.py")):
        assert digest(ROOT / "methods" / file) == methods[key]
    print("Checked four survey cycles, 66 matched training passes, 80 omission fits, 160 exposures, coverage and method pins.")


def build(output):
    output = output_dir(output)
    output.mkdir(parents=True, exist_ok=True)
    def write(name, records):
        with (output / name).open("x", encoding="utf-8", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerows(records)
    m = read(MATCH / "overall.csv")
    def get(label, field):
        return float(one(m, endpoint=label, roster="eligible_families", inference="crossed_people_seeds")[field])
    rows = [["method","people","member_MAE_pp","centre_MAE_pp","averaging_gain_pp","centre_MSE_pp2","variance_pp2","member_MSE_pp2"]]
    for method in ("M1", "M2"):
        member, centre, cmse, variance, mse = (get(k, method) for k in (
            "family_mae_bf_pp","centre_mae_bf_pp","family_centre_mse_bf_pp2","within_variance_bf_pp2","family_mse_bf_pp2"))
        accurate(mse, cmse + variance)
        rows.append([method,294,*[f"{x:.3f}" for x in (member,centre,member-centre,cmse,variance,mse)]])
    write("S1_aggregation.csv",rows)
    grid = read(OM / "contrasts.csv")
    cfg = json.loads((ROOT / "configs" / (OM.name + ".json")).read_bytes())
    levels = read(OM / "levels.csv")
    assert len(grid) == 14 and len(levels) == 3
    headers = ["operation","people","seeds","omitted_change_pp","represented_change_pp","extra_change_pp","extra_low_pp","extra_high_pp"]
    rows = [headers]
    for m in cfg["mappings"]:
        label = m["operation"]
        omitted = one(grid, endpoint="matrix", omitted=label, evaluated=label)
        seen = one(grid, endpoint="seen_shift", evaluated=label)
        gap = one(grid, endpoint="excluded_minus_seen", evaluated=label)
        accurate(gap["delta"], float(omitted["delta"]) - float(seen["delta"]))
        rows.append([label,283,10,omitted["delta"],seen["delta"],gap["delta"],gap["lo"],gap["hi"]])
    fields = ("excluded_shift", "seen_shift", "excluded_minus_seen")
    pooled = [one(levels,endpoint=k) for k in fields]
    for i, r in enumerate(pooled):
        accurate(r["delta"],mean(float(row[3+i]) for row in rows[1:]))
        accurate(r["delta"],float(r["M2"])-float(r["M1"]))
    assert [r["delta"] for r in pooled] == ["-0.604", "-0.614", "0.010"]
    rows.append(["pooled",283,10,*[r["delta"] for r in pooled],pooled[2]["lo"],pooled[2]["hi"]])
    write("S2_omission.csv",rows)
    main = read(OM / "main_outcomes.csv")
    sensitivity = read(AGG / "omission_sensitivity.csv")
    rows = [["draws","endpoint","people","unit","lower","upper","lower_sign","status"]]
    names = ["original_MAE_all", "original_MAE_I4", "excluded_shift_I4", "reduction_pct"]
    for label, roster in zip(names, ["all","I4","I4","I4"]):
        if label == "reduction_pct":
            z = one(read(OM / "percentage_reduction.csv"),group="pooled")
            rows.append([5000,label,283,"%",z["lo"],z["hi"],"positive","archived"])
        else:
            z = one(main,group="pooled",roster=roster,endpoint=label.rsplit("_",1)[0])
            rows.append([5000,label,z["participants"],"pp",z["lo"],z["hi"],z["lo_direction"] or "negative","archived"])
    for n in ("50000","500000"):
        for label in names:
            r = one(sensitivity, draws=n,endpoint=label)
            rows.append([n,label,r["people"],r["units"],r["low"],r["high"],"positive" if float(r["low"])>0 else "negative","extension"])
    write("S3_resampling.csv",rows)
    print("Supplementary tables S1–S3 regenerated. Rounded inputs, no new draws.")


if __name__ == "__main__":
    import argparse
    from evidence import validate
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT.parent / "reader-output/supplement")
    validate()
    check_evidence()
    build(parser.parse_args().output)

