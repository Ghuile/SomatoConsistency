"""Finite-family error and paired participant inference for body-fat predictions."""

import csv
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import numpy as np


ORIGINAL_COLUMNS = ("original_prediction_bf_pp", "original_error_bf_pp", "original_abs_error_bf_pp")
FAMILY_COLUMNS = (
    "family_prediction_centre_bf_pp",
    "family_mse_bf_pp2",
    "family_centre_mse_bf_pp2",
    "within_variance_bf_pp2",
    "family_mae_bf_pp",
    "range_bf_pp",
    "within_sd_bf_pp",
)
CONTRAST_ENDPOINTS = (
    "original_abs_error_bf_pp",
    "family_mse_bf_pp2",
    "family_centre_mse_bf_pp2",
    "within_variance_bf_pp2",
    "family_mae_bf_pp",
    "range_bf_pp",
)
CONTRASTS = (("M1", "M0_exposure"), ("M2", "M1"), ("M2", "M0_exposure"))


def read_csv(path):
    with Path(path).open(newline="", encoding="utf-8-sig") as stream:
        return list(csv.DictReader(stream))


def write_csv(path, rows):
    with Path(path).open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def finite_family_metrics(predictions, label):
    """Reduce only the last axis, using finite-set (population) variance."""
    predictions = np.asarray(predictions, dtype=np.float64)
    if predictions.shape[-1] < 2:
        raise ValueError("Sensitivity requires at least two supported members")
    centre = predictions.mean(axis=-1)
    errors = predictions - label
    return (
        centre,
        np.mean(errors**2, axis=-1),
        (centre - label) ** 2,
        np.mean((predictions - centre[..., None]) ** 2, axis=-1),
        np.mean(np.abs(errors), axis=-1),
        np.ptp(predictions, axis=-1),
        np.std(predictions, axis=-1, ddof=0),
    )


def original_metrics(predictions, labels):
    error = predictions - labels
    sst = np.sum((labels - labels.mean()) ** 2)
    return {
        "original_mae_bf_pp": float(np.abs(error).mean()),
        "original_rmse_bf_pp": float(np.sqrt(np.mean(error**2))),
        "original_signed_bias_bf_pp": float(error.mean()),
        "original_r2": float(1 - np.sum(error**2) / sst) if sst else None,
        "original_prediction_sd_bf_pp": float(predictions.std(ddof=0)),
    }


def flag(value):
    if value not in {"0", "1"}:
        raise ValueError(f"Expected a binary flag in the prediction index, got {value!r}")
    return value == "1"


@dataclass
class ParticipantMetrics:
    ids: list
    labels: np.ndarray
    sizes: np.ndarray
    conditions: list
    seeds: list
    values: dict

    def populations(self):
        return {
            "all_accuracy": np.ones(len(self.ids), dtype=bool),
            "eligible_families": self.sizes >= 2,
            "five_member_families": self.sizes == 5,
        }

    def per_participant(self):
        for condition_index, condition in enumerate(self.conditions):
            for seed_index, seed in enumerate([*self.seeds, "ensemble"]):
                for person, participant in enumerate(self.ids):
                    yield {
                        "condition": condition,
                        "estimand": "prediction_ensemble" if seed == "ensemble" else "individual_seed",
                        "seed": seed,
                        "source_participant_id": participant,
                        "dxa_bf_pp": self.labels[person],
                        "eligible_family_members": self.sizes[person],
                        **{
                            name: float(values[condition_index, seed_index, person])
                            if np.isfinite(values[condition_index, seed_index, person]) else None
                            for name, values in self.values.items()
                        },
                    }


def calculate_participants(rows, protocol, conditions, seeds, atol):
    groups = defaultdict(dict)
    membership = {}
    label_by_id = {}
    family_by_id = {}
    for row in rows:
        if row["protocol"] != protocol:
            raise ValueError(f"Unexpected protocol {row['protocol']!r}")
        person = row["source_participant_id"]
        variant = row["variant_id"]
        family = row["family_id"]
        label = float(row["dxa_bf_pp"])
        prediction = float(row["prediction_bf_pp"])
        if not person or not variant or not family or not np.isfinite([label, prediction]).all():
            raise ValueError("Empty identifier or non-finite prediction/label")
        if label_by_id.setdefault(person, label) != label or family_by_id.setdefault(person, family) != family:
            raise ValueError(f"Unstable label or family link for {person}")
        flags = (flag(row["is_original_body"]), flag(row["eligible_family_member"]))
        key = person, variant
        if membership.setdefault(key, flags) != flags:
            raise ValueError(f"Conditions disagree on family membership of {key}")
        group = groups[row["condition"], int(row["seed"])]
        if key in group:
            raise ValueError(f"Duplicate prediction for {key}")
        group[key] = prediction

    expected_groups = {(condition, seed) for condition in conditions for seed in seeds}
    if groups.keys() != expected_groups:
        raise ValueError("Prediction condition or seed coverage differs from the frozen configuration")
    for group_id, group in groups.items():
        if group.keys() != membership.keys():
            raise ValueError(f"Prediction variant coverage differs for {group_id}")

    variants = defaultdict(list)
    for person, variant in sorted(membership):
        variants[person].append(variant)
    ids = sorted(variants)
    if len(set(family_by_id.values())) != len(ids):
        raise ValueError("Each analysis participant must map to one distinct source family")
    labels = np.asarray([label_by_id[person] for person in ids], dtype=np.float64)
    shape = len(conditions), len(seeds) + 1, len(ids)
    values = {name: np.full(shape, np.nan) for name in (*ORIGINAL_COLUMNS, *FAMILY_COLUMNS)}
    sizes = np.zeros(len(ids), dtype=int)
    for index, person in enumerate(ids):
        keys = [(person, variant) for variant in variants[person]]
        original = [key for key in keys if membership[key][0]]
        retained = [key for key in keys if membership[key][1]]
        if len(original) != 1:
            raise ValueError(f"Expected one original-body prediction for {person}")
        sizes[index] = len(retained)
        label = labels[index]
        people_predictions = np.asarray(
            [[[groups[condition, seed][key] for key in keys] for seed in seeds] for condition in conditions],
            dtype=np.float64,
        )
        ensemble = people_predictions.mean(axis=1, keepdims=True)
        predictions = np.concatenate((people_predictions, ensemble), axis=1)
        original_prediction = predictions[..., keys.index(original[0])]
        original_error = original_prediction - label
        for name, value in zip(ORIGINAL_COLUMNS, (original_prediction, original_error, np.abs(original_error))):
            values[name][..., index] = value

        if len(retained) >= 2:
            family_predictions = predictions[..., [keys.index(key) for key in retained]]
            for name, value in zip(FAMILY_COLUMNS, finite_family_metrics(family_predictions, label)):
                values[name][..., index] = value

    np.testing.assert_allclose(
        values["family_mse_bf_pp2"],
        values["family_centre_mse_bf_pp2"] + values["within_variance_bf_pp2"],
        rtol=0, atol=atol,
    )
    return ParticipantMetrics(ids, labels, sizes, conditions, seeds, values)


def aggregate_metrics(metrics):
    rows = []
    for population, keep in metrics.populations().items():
        if not keep.any():
            continue
        for i, condition in enumerate(metrics.conditions):
            condition_rows = []
            for j, seed in enumerate([*metrics.seeds, "ensemble"]):
                row = original_metrics(metrics.values["original_prediction_bf_pp"][i, j, keep], metrics.labels[keep])
                if population != "all_accuracy":
                    for name in FAMILY_COLUMNS:
                        row[f"mean_{name}"] = float(metrics.values[name][i, j, keep].mean())
                    for name in ("range_bf_pp", "within_sd_bf_pp"):
                        values = metrics.values[name][i, j, keep]
                        for tail, fraction in (("median", 0.5), ("p90", 0.9), ("p95", 0.95), ("max", 1)):
                            row[f"{tail}_{name}"] = float(np.quantile(values, fraction))
                condition_rows.append(row)
                rows.append({
                    "population": population, "n_participants": int(keep.sum()), "condition": condition,
                    "estimand": "prediction_ensemble" if seed == "ensemble" else "individual_seed",
                    "seed": seed, **row,
                })
            means = {
                key: float(np.mean([row[key] for row in condition_rows[:-1]])) if value is not None else None
                for key, value in condition_rows[0].items()
            }
            rows.append({
                "population": population, "n_participants": int(keep.sum()), "condition": condition,
                "estimand": "mean_individual_seed_metrics", "seed": "", **means,
            })
    # Missing family metrics on the full accuracy cohort are deliberately blank.
    columns = dict.fromkeys(key for row in rows for key in row)
    return [{key: row.get(key) for key in columns} for row in rows]


def bootstrap_draws(n_people, n_seeds, settings):
    """Reproduce the historical draw order, interleaving people and paired seeds."""
    rng = np.random.Generator(np.random.PCG64(settings["seed"]))
    initial_state = rng.bit_generator.state
    people = np.empty((settings["draws"], n_people), dtype=np.int64)
    seeds = np.empty((settings["draws"], n_seeds), dtype=np.int64)
    for draw in range(settings["draws"]):
        people[draw] = rng.integers(n_people, size=n_people)
        seeds[draw] = rng.integers(n_seeds, size=n_seeds)
    return people, seeds, initial_state, rng.bit_generator.state


def paired_means(differences, participants, seeds):
    """One participant index simultaneously moves every fitted model's observation."""
    conditional = differences[:, participants].mean(axis=(0, 2))
    crossed = differences[seeds[:, :, None], participants[:, None, :]].mean(axis=(1, 2))
    return conditional, crossed


def contrast_metrics(metrics, settings, atol):
    if settings["bit_generator"] != "PCG64":
        raise ValueError("Expected the documented PCG64 bootstrap")
    estimates = []
    individual = []
    states = {}
    for population, keep in metrics.populations().items():
        if not keep.any():
            continue
        participants, seeds, initial, final = bootstrap_draws(int(keep.sum()), len(metrics.seeds), settings)
        states[population] = {
            "participant_order": np.asarray(metrics.ids)[keep].tolist(),
            "seed_order": metrics.seeds,
            "state_before_draws": initial,
            "state_after_draws": final,
        }
        endpoints = CONTRAST_ENDPOINTS[:1] if population == "all_accuracy" else CONTRAST_ENDPOINTS
        for treatment, baseline in CONTRASTS:
            i, j = metrics.conditions.index(treatment), metrics.conditions.index(baseline)
            differences = {name: metrics.values[name][i][:, keep] - metrics.values[name][j][:, keep]
                           for name in endpoints}
            if population != "all_accuracy":
                np.testing.assert_allclose(
                    differences["family_mse_bf_pp2"],
                    differences["family_centre_mse_bf_pp2"] + differences["within_variance_bf_pp2"],
                    atol=atol, rtol=0,
                )
            for name, delta in differences.items():
                conditional, crossed = paired_means(delta[:-1], participants, seeds)
                conditional_ci = np.quantile(conditional, settings["quantiles"], method=settings["quantile_method"])
                crossed_ci = np.quantile(crossed, settings["quantiles"], method=settings["quantile_method"])
                common = {
                    "population": population, "n_participants": int(keep.sum()),
                    "contrast": f"{treatment}-{baseline}", "endpoint": name,
                }
                estimates.append({
                    **common,
                    "mean_individual_seed_effect": float(delta[:-1].mean()),
                    "conditional_low": float(conditional_ci[0]),
                    "conditional_high": float(conditional_ci[1]),
                    "crossed_low": float(crossed_ci[0]),
                    "crossed_high": float(crossed_ci[1]),
                    "prediction_ensemble_effect": float(delta[-1].mean()),
                })
                for seed, participant_effects in zip(metrics.seeds, delta[:-1]):
                    individual.append({**common, "seed": seed, "effect": float(participant_effects.mean())})
    return estimates, individual, states
