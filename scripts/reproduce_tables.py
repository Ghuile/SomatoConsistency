"""Recreate archived Tables 1–7 from the reader summaries."""

import argparse
import csv
import json
from pathlib import Path

from evidence import (
    ROOT,
    RESULTS,
    EV,
    AGG,
    read,
    one,
    digest,
    validate,
    output_dir,
)

REVIEW = RESULTS / "SC-REVIEW-REANALYSIS-01-v1"
WAIST = RESULTS / "SC-SELECTIVITY-01-v1"
REPLICATION = RESULTS / "SC-DIRECTION-REPLICATION-01-v1"


def signed_limit(value):
    """Table 5 shows a nonzero bound rounding to zero without a direction."""
    bound = float(value)
    text = format(bound, "+.3f")
    if text in ("+0.000", "-0.000"):
        return "≈0.000" if bound else "0.000"
    return text.replace("-", "−")


def displayed_lower(row):
    direction = row["lo_direction"]
    if direction:
        if direction not in ("positive", "negative") or float(row["lo"]) != 0:
            raise ValueError("Unexpected near-zero lower bound")
        return "≈0.000"
    return signed_limit(row["lo"])


def tables(output):
    validate()
    output = output_dir(output)
    output.mkdir(parents=True, exist_ok=True)
    ag, rev, w2, w4 = AGG, EV, REVIEW, REPLICATION
    rows = read
    built = {}

    def fmt(x, d=3, sign=False):
        return format(float(x), ("+" if sign else "") + "." + str(d) + "f").replace("-", "−")

    def ci(r, k="delta", a="low", b="high", places=3):
        return f"{fmt(r[k], places, True)} [{fmt(r[a], places, True)}, {fmt(r[b], places, True)}]"

    def write_csv(f, table):
        with f.open("w", encoding="utf-8", newline="") as stream:
            csv.writer(stream, lineterminator="\n").writerows(table)

    def table(n, t):
        assert len({len(r) for r in t}) == 1
        name = f"Table_{n:02}.csv"
        write_csv(output / name, t)
        built[name] = digest(output / name)

    def close(a, b, tol=1e-10):
        assert abs(float(a) - float(b)) < tol, (a, b)

    m = rows(w2 / "overall.csv")

    def match_row(e, pop="eligible_families"):
        return one(m, roster=pop, inference="crossed_people_seeds", endpoint=e)

    t = [["Endpoint", "People", "M1", "M2", "M2 − M1 [95% interval]"]]
    for label, e, pop in [
        ("Prediction range", "range_bf_pp", "eligible_families"),
        ("Original MAE, all", "original_abs_error_bf_pp", "all_accuracy"),
        ("Original MAE, families", "original_abs_error_bf_pp", "eligible_families"),
        ("Mean of member errors", "family_mae_bf_pp", "eligible_families"),
        ("Error of family mean", "centre_mae_bf_pp", "eligible_families"),
        ("MSE of family mean (pp²)", "family_centre_mse_bf_pp2", "eligible_families"),
        ("Within-family variance (pp²)", "within_variance_bf_pp2", "eligible_families"),
        ("Mean member MSE (pp²)", "family_mse_bf_pp2", "eligible_families"),
    ]:
        r = match_row(e, pop)
        other = one(rows(rev / "accuracy_contrasts.csv"), endpoint=e, people=r["n"])
        for field in ["M1", "M2", "delta", "low", "high"]:
            close(r[field], other[field])
        t.append([label, r["n"], fmt(r["M1"]), fmt(r["M2"]), ci(r)])
    for field in ["M1", "M2", "delta"]:
        close(
            match_row("family_mse_bf_pp2")[field],
            sum(
                float(match_row(z)[field]) for z in ("family_centre_mse_bf_pp2", "within_variance_bf_pp2")
            ),
        )
    table(1, t)
    t = [["Predictor", "Inputs", "MAE", "RMSE", "Bias", "R²"]]
    controls = rows(ag / "VALIDATION11_BASELINES.csv")
    cnn = rows(ag / "AUDIT3_STATS_ENSEMBLES.csv")
    for label, inputs, model in [
        ("Sex-group mean", "Sex", "recorded_sex"),
        ("Relative fat mass", "Height, waist, sex", "RFM_"),
        ("Lee, Eq. 2", "Height, waist, weight, age, sex, race", "Lee2017"),
        ("Deurenberg", "BMI, age, sex", "Deurenberg"),
        ("Boosted trees", "Four inputs", "F2_HGB"),
        ("Numerical MLP", "Four inputs", "F2_MLP"),
        ("Frontal M0", "Original repeated, sex", "M0_exposure"),
        ("Frontal M1", "Mask, sex", "M1"),
        ("Frontal M2", "Mask, sex", "M2"),
    ]:
        if model.startswith("M"):
            r = one(cnn, objective=model)
            assert r["n_accuracy"] == "300"
        else:
            (r,) = [x for x in controls if x["model"].startswith(model)]
            assert r["n"] == "300"
        t.append([label, inputs, fmt(r["mae"]), fmt(r["rmse"]), fmt(r["bias"], 3, True), fmt(r["r2"])])
    table(2, t)
    hist = rows(ag / "robustness07_ensemble.csv")
    config = rows(rev / "visual_selection.csv")
    tails = rows(ag / "SAVED_DISTRIBUTION_SUBGROUP_AGGREGATES.csv")
    labels = {
        "cnn_frontal": "Frontal CNN",
        "cnn_multiview": "Multiview CNN",
        "deit_frontal": "Frontal DeiT",
        "deit_multiview": "Multiview DeiT",
    }
    t = [["Model", "Passes", "Original MAE", "Mean range", "M2 max"]]
    for k, label in labels.items():
        a = [one(hist, model_id=k, objective=obj) for obj in ("M0", "M1", "M2")]
        b = [one(config, model=k, objective=obj) for obj in ("M0", "M1", "M2")]
        c = one(tails, analysis="visual_robustness", model_id=k, objective="M2", subgroup_type="all")
        assert all(r["n"] == "300" and r["family_n"] == "294" for r in a)
        t.append(
            [
                label,
                " / ".join(r["passes"] for r in b),
                *[" / ".join(fmt(r[col]) for r in a) for col in ("mae", "mean_range")],
                fmt(c["max_range"]),
            ]
        )
    table(3, t)
    t = [["Model", "Updates", "λ", "Range change", "Original MAE change"]]
    for k, label in labels.items():
        r = one(rows(rev / "equation3_aggregate.csv"), model_id=k)
        a = [x for x in rows(rev / "equation3_corrected.csv") if x["model_id"] == k]
        assert len(a) == 2 and len({(x["updates"], x["lambda_M2"]) for x in a}) == 1
        t.append(
            [
                label,
                a[0]["updates"],
                format(float(a[0]["lambda_M2"]), "g"),
                ci(r, "range_mean", "range_low", "range_high"),
                ci(r, "mae_mean", "mae_low", "mae_high"),
            ]
        )
    table(4, t)
    rep = rows(w4 / "main_outcomes.csv")
    t = [["Seeds", "Endpoint", "People", "M1", "M2", "M2 − M1 [95% interval]"]]
    for r in rep:
        group = r["group"]
        avail = r["roster"] == "available"
        if avail and group != "pooled":
            continue
        name = (
            "Original MAE"
            if r["endpoint"] == "original_MAE"
            else ("Available shift" if avail else "Omitted shift")
        )
        t.append(
            [
                {"historical": "First 3", "additional": "Added 7", "pooled": "All 10"}[group],
                name,
                r["participants"],
                fmt(r["M1"]),
                fmt(r["M2"]),
                f"{fmt(r['delta'], sign=True)} [{displayed_lower(r)}, {signed_limit(r['hi'])}]",
            ]
        )
    table(5, t)
    t = [["BMI", "Matched MAE", "Omission MAE", "Four", "Omitted shift", "Any", "Repair"]]
    for b in ["<25", "25–<30", "≥30"]:
        f = one(
            rows(w2 / "bmi_contrasts.csv"),
            roster="all_accuracy",
            inference="crossed_people_seeds",
            bmi3=b,
        )

        def bmi(ros, ep):
            return one(
                rows(w4 / "bmi_contrasts.csv"),
                group="pooled",
                scoring="mean_individual_fit_loss",
                bmi3=b,
                roster=ros,
                endpoint=ep,
            )

        a = bmi("all", "original_MAE")
        v = bmi("I4", "excluded_shift")
        c = one(rows(w2 / "availability.csv"), axis="bmi3", stratum=b)
        assert (
            f["n"] == a["participants"] == c["intended"] == "100"
            and v["participants"] == c["four_operations"]
        )
        t.append(
            [
                b,
                ci(f, places=2),
                ci(a, "delta", "lo", "hi", 2),
                v["participants"],
                ci(v, "delta", "lo", "hi", 2),
                c["any_family"],
                c["complete_repair"],
            ]
        )
    table(6, t)
    t = [["Reference", "First retained", "Mean error", "Closest (oracle)"]]
    for lab, key in [("NOMO (24)", "nomo"), ("HBW (9)", "hbw")]:
        pool = [x for x in rows(rev / "model_space_comparisons.csv") if x["protocol"].startswith(key)]
        t.append(
            [lab]
            + [
                ci(one(pool, endpoint=x), "mean", places=2)
                for x in ("first_retained", "coverage_full_mean_mean_mm", "coverage_full_mean_best_mm")
            ]
        )
    table(7, t)
    expected = json.loads((ROOT / "provenance/revision.json").read_bytes())["archive_paper_tables"]
    if built != expected or any(digest(ROOT / "tables" / name) != h for name, h in built.items()):
        raise ValueError("Regenerated table bytes differ from the reference tables")
    return built


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT.parent / "reader-output/tables")
    out = parser.parse_args().output
    tables(out)
    print(f"Rebuilt archived Tables 1–7. All seven CSVs match in {out}")
