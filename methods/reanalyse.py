"""Reanalyse authorised predictions, or run a wholly artificial example.

See docs/reanalysis.md for the input contract, estimands and stream order.
No fitting, model inference, external services or automatic downloads.
"""

import argparse
import csv
import math
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np


OPERATIONS = ("abdominal_projection", "torso_taper", "gluteal_projection",
              "upper_lower_distribution")
SEEDS = ("1729", "2718", "3141", "4240682528", "3528801933", "2101532905",
         "1443386875", "3529192575", "1095227767", "386463878")
FIRST = SEEDS[:3]
MATCHED, OMISSION, FIXED = 2026110111, 2026121201, 2026121203
ORIGINAL = "original"
FIELDS = {
    "people": ("person", "target", "anchor", *OPERATIONS),
    "matched": ("person", "seed", "candidate", "M1", "M2"),
    "omission": ("person", "seed", "omitted", "candidate", "M1", "M2"),
    "direct": ("person", "seed", "prediction"),
}


@dataclass(frozen=True)
class Person:
    target: float
    anchor: str
    alternatives: tuple

    @property
    def family(self):
        return (self.anchor,) + tuple(v for v in self.alternatives if v) if self.anchor else ()

    @property
    def inputs(self):
        return (ORIGINAL,) + tuple(v for v in self.family if v != ORIGINAL)


def records(directory, kind):
    """Read just the named schema. Preserve identifiers and seeds as strings."""
    with (directory / (kind + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        columns = reader.fieldnames or []
        expected = set(FIELDS[kind])
        if kind == "matched" and "M0" in columns:
            expected.add("M0")
        if len(columns) != len(expected) or set(columns) != expected:
            raise ValueError(f"Unexpected or duplicate column in {kind}.csv")
        for row in reader:
            if None in row or any(v is None or v.strip() != v for v in row.values()):
                raise ValueError(f"Invalid field count or outer whitespace in {kind}.csv")
            yield row


def number(field):
    try:
        value = float(field)
    except (TypeError, ValueError):
        raise ValueError("Missing or non-numeric score") from None
    if not math.isfinite(value):
        raise ValueError("Non-finite score")
    return value


def roster(rows):
    people = {}
    for row in rows:
        person = row["person"]
        if not person or person in people:
            raise ValueError("Blank or duplicate person key")
        entry = Person(number(row["target"]), row["anchor"],
                       tuple(row[op] for op in OPERATIONS))
        if not 0 <= entry.target <= 100:
            raise ValueError("Target outside percentage scale")
        if bool(entry.anchor) != any(entry.alternatives):
            raise ValueError("A family requires an anchor and at least one alternative")
        if ORIGINAL in entry.alternatives or len(set(entry.family)) != len(entry.family):
            raise ValueError("Repeated or invalid family member")
        people[person] = entry
    if not people:
        raise ValueError("Empty roster")
    return dict(sorted(people.items()))


def indexed(rows, people, kind):
    """Require each declared prediction once, including off-diagonal cells."""
    omission = kind == "omission"
    seeds = SEEDS if omission else FIRST
    expected = sum(1 if kind == "direct" else len(person.inputs)
                   for person in people.values()) * len(seeds)
    if omission:
        expected *= len(OPERATIONS)
    predictions = {}
    labels = None
    for row in rows:
        i, z = row["person"], row["seed"]
        if i not in people or z not in seeds:
            raise ValueError("Unknown person or seed")
        key = (i, z)
        names = ("prediction",)
        if kind != "direct":
            v = row["candidate"]
            if v not in people[i].inputs:
                raise ValueError("Unknown candidate")
            key += (v,)
            names = ("M1", "M2", "M0") if "M0" in row else ("M1", "M2")
        if omission:
            if row["omitted"] not in OPERATIONS:
                raise ValueError("Unknown omission fold")
            key += (row["omitted"],)
        if key in predictions:
            raise ValueError(f"Duplicate prediction key in {kind}")
        if labels is not None and labels != names:
            raise ValueError("Inconsistent predictor columns")
        labels = names
        predictions[key] = tuple(number(row[f]) for f in names)
    if len(predictions) != expected:
        raise ValueError(f"Missing required prediction in {kind}")
    return predictions


def resample(values, stream, draws, *, fixed=False, chunk=512):
    """People x paired seeds x statistics. Fixed ensembles have one score column.

    Each replicate draws people, then seeds. Evaluate the Cartesian product
    using integer multiplicities, keeping members and operations together.
    """
    x = np.asarray(values, dtype=np.float64)
    if x.ndim != 3 or min(x.shape) == 0 or not np.isfinite(x).all():
        raise ValueError("Incomplete or non-finite bootstrap array")
    n, s, k = x.shape
    if (fixed and s != 1) or draws < 1 or chunk < 1:
        raise ValueError("Invalid draw settings or fixed ensemble shape")
    rng = np.random.Generator(np.random.PCG64(stream))
    result = np.empty((draws, k), dtype=np.float64)
    for start in range(0, draws, chunk):
        width = min(chunk, draws - start)
        if fixed:
            indices = rng.integers(n, size=(width, n))
            estimate = x[:, 0][indices].mean(axis=1)
        else:
            people = np.empty((width, n), dtype=np.int64)
            fits = np.empty((width, s), dtype=np.int64)
            for b in range(width):
                people[b] = np.bincount(rng.integers(n, size=n), minlength=n)
                fits[b] = np.bincount(rng.integers(s, size=s), minlength=s)
            by_seed = np.einsum("bn,nsk->bsk", people, x)
            estimate = np.einsum("bsk,bs->bk", by_seed, fits) / (n * s)
        result[start:start+width] = estimate
    return result


def percentage(m1, m2):
    if np.any(m1 <= 0):
        raise ValueError("Percentage reduction undefined for zero reference shift")
    return 100 * (1 - m2 / m1)


def summarise(group, population, outcomes, stream, draws, *, fixed=False,
              methods=("M1", "M2"), reduction=False, stages=None):
    """Each outcome has shape people x paired seeds x methods."""
    x = np.stack(list(outcomes.values()), axis=2)
    means = x.mean(axis=(0, 1))
    changes = x[..., 1] - x[..., 0]
    if reduction:
        # The first outcome is the complete-panel omitted shift.
        changes = np.concatenate([changes, x[:, :, 0, :]], axis=2)
    sims = resample(changes, stream, draws, fixed=fixed)
    if reduction:
        ratios = percentage(sims[:, -2], sims[:, -1])
        sims = np.column_stack([sims[:, :-2], ratios])
    for count in stages or (draws,):
        lo, hi = np.quantile(sims[:count], [0.025, 0.975], axis=0, method="linear")
        names = tuple(outcomes) + (("shift_reduction",) if reduction else ())
        for j, endpoint in enumerate(names):
            is_ratio = endpoint == "shift_reduction"
            a, b = means[0 if is_ratio else j]
            unit = "percent" if is_ratio else "pp^2" if endpoint in (
                "centre_mse", "variance", "member_mse") else "pp"
            yield dict(group=group, population=population, people=len(x),
                       fits=len(FIRST) if fixed else x.shape[1], endpoint=endpoint,
                       unit=unit, reference=methods[0], comparison=methods[1],
                       reference_mean="" if is_ratio else float(a),
                       comparison_mean="" if is_ratio else float(b),
                       effect=float(percentage(a, b) if is_ratio else b-a),
                       lower=float(lo[j]), upper=float(hi[j]), draws=count,
                       stream=stream, sampling="people" if fixed else "people_and_fits")


def family_scores(arrays, targets):
    """One array per family, with member, seed and method axes."""
    means = np.stack([v.mean(axis=0) for v in arrays])
    residuals = [v-y for v, y in zip(arrays, targets, strict=True)]
    centre_error = means - targets[:, None, None]
    return {
        "range": np.stack([np.ptp(v, axis=0) for v in arrays]),
        "member_mae": np.stack([abs(v).mean(0) for v in residuals]),
        "centre_mae": abs(centre_error),
        "centre_mse": centre_error**2,
        "variance": np.stack([v.var(axis=0, ddof=0) for v in arrays]),
        "member_mse": np.stack([(v**2).mean(0) for v in residuals]),
    }


def matched(people, rows, draws=5000, direct=None):
    scores = indexed(rows, people, "matched")
    target = np.array([p.target for p in people.values()])
    has_family = np.array([bool(p.family) for p in people.values()])
    if not has_family.any():
        raise ValueError("No eligible families")

    def by_seed(i, v):
        return np.array([scores[i, z, v] for z in FIRST])

    original = np.stack([by_seed(i, ORIGINAL) for i in people])
    families = [np.stack([by_seed(i, v) for v in p.family])
                for i, p in people.items() if p.family]
    y = target[:, None, None]
    err = abs(original - y)
    metrics = family_scores(families, target[has_family])
    yield from summarise("matched", "all", {"original_mae": err[..., :2]}, MATCHED, draws)
    outcomes = {"original_mae": err[has_family, :, :2]}
    outcomes.update({k: v[..., :2] for k, v in metrics.items()})
    yield from summarise("matched", "families", outcomes, MATCHED, draws)
    if err.shape[-1] == 3:
        for population, label, values in [("all", "original_mae", err),
                                          ("families", "range", metrics["range"])]:
            yield from summarise("matched", population, {label: values[..., [2, 0]]},
                                 MATCHED, draws, methods=("M0", "M1"))

    # Average each prediction over fits before taking a range or evaluating loss.
    fixed_err = abs(original.mean(axis=1, keepdims=True) - y)
    ensemble = [v.mean(axis=1, keepdims=True) for v in families]
    fixed = family_scores(ensemble, target[has_family])
    yield from summarise("fixed", "all", {"original_mae": fixed_err[..., :2]},
                         FIXED, draws, fixed=True)
    outcomes = {"original_mae": fixed_err[has_family, :, :2]}
    outcomes.update({k: fixed[k][..., :2] for k in ("range", "member_mae", "centre_mae")})
    yield from summarise("fixed", "families", outcomes, FIXED, draws, fixed=True)
    if direct is not None:
        predictor = indexed(direct, people, "direct")
        direct_mean = np.array([[predictor[i, z][0] for z in FIRST] for i in people]).mean(1)
        reference = abs(direct_mean - target)[:, None]
        pair = np.stack([reference, fixed_err[..., 1]], axis=2)
        yield from summarise("fixed", "all", {"original_mae": pair}, MATCHED,
                             draws, fixed=True, methods=("direct", "M2"))
        member = np.stack([reference[has_family], fixed["member_mae"][..., 1]], axis=2)
        yield from summarise("fixed", "families",
                             {"original_mae": pair[has_family], "member_mae": member},
                             OMISSION, draws, fixed=True, methods=("direct", "M2"))


def omission_arrays(people, rows):
    scores = indexed(rows, people, "omission")
    complete = np.array([all(p.alternatives) for p in people.values()])
    if not complete.any():
        raise ValueError("No complete four-operation families")
    original, available, omitted, represented = [], [], [], []
    for i, p in people.items():
        # Every method uses the same order, regardless of CSV row order.
        def panel(v):
            return np.array([[scores[i, z, v, fold] for fold in OPERATIONS] for z in SEEDS])

        original.append(abs(panel(ORIGINAL) - p.target).mean(axis=1))
        if not p.family:
            continue
        anchor = panel(p.anchor)
        retained, other = [], []
        for op, v in enumerate(p.alternatives):
            if v:
                distance = abs(panel(v) - anchor)
                retained.append(distance[:, op, :])
                other.append(np.delete(distance, op, axis=1).mean(axis=1))
        available.append(np.mean(retained, axis=0))
        if len(retained) == len(OPERATIONS):
            omitted.append(np.stack(retained, axis=2))
            represented.append(np.stack(other, axis=2))
    return (np.stack(original), complete, np.stack(available),
            np.stack(omitted), np.stack(represented))


def omission(people, rows, draws=5000, extend=False):
    if extend and draws != 5000:
        raise ValueError("Use the 5000-draw baseline with --extend")
    original, complete, available, held, seen = omission_arrays(people, rows)
    omitted = held.mean(axis=3)
    represented = seen.mean(axis=3)
    difference = omitted - represented
    groups = (("first3", slice(0, 3)), ("added7", slice(3, None)),
              ("all10", slice(None)))
    for label, subset in groups:
        joint = {"omitted_shift": omitted[:, subset],
                 "original_mae": original[complete, subset],
                 "represented_shift": represented[:, subset],
                 "extra_shift": difference[:, subset]}
        if label == "all10":
            for j, op in enumerate(OPERATIONS):
                joint["omitted_" + op] = held[..., j]
                joint["represented_" + op] = seen[..., j]
                joint["extra_" + op] = held[..., j] - seen[..., j]
        yield from summarise(label, "complete", joint, OMISSION, draws, reduction=True)
        yield from summarise(label, "all", {"original_mae": original[:, subset]},
                             OMISSION, draws)
        yield from summarise(label, "available", {"omitted_shift": available[:, subset]},
                             OMISSION, draws)
    if extend:
        # Repeat the same pooled stream. Store only the endpoint samples for
        # quantiles, keeping participant/seed index storage bounded by chunk.
        for population, outcomes in (
            ("complete", {"omitted_shift": omitted, "original_mae": original[complete]}),
            ("all", {"original_mae": original}),
        ):
            yield from summarise("sensitivity", population, outcomes, OMISSION, 500000,
                                 reduction=population == "complete", stages=(50000, 500000))


def example():
    """Invented numbers for schema and arithmetic tests, unrelated to study rows."""
    tables = {key: [] for key in FIELDS}
    specs = [(ORIGINAL, 4), ("repair", 4), (ORIGINAL, 1), ("", 0)]
    for j, (anchor, n) in enumerate(specs):
        i, target = f"toy{j}", 20 + 3*j
        alts = tuple(f"shape{k}" if k < n else "" for k in range(4))
        record = dict(person=i, target=target, anchor=anchor)
        record.update(zip(OPERATIONS, alts))
        tables["people"].append(record)
        for t, z in enumerate(SEEDS):
            if z in FIRST:
                tables["direct"].append(dict(person=i, seed=z, prediction=target + t - 1))
            for v in Person(target, anchor, alts).inputs:
                m = alts.index(v)+1 if v in alts else 0
                base = target + (t % 3) - 1 + j
                if z in FIRST:
                    tables["matched"].append(dict(person=i, seed=z, candidate=v,
                        M0=base + 3*m, M1=base + 2*m, M2=base + m + 1))
                for k, op in enumerate(OPERATIONS):
                    # Repaired anchors differ from the original. A partial family
                    # deliberately has a larger shift than either complete family.
                    centre = base + (v != ORIGINAL and anchor != ORIGINAL) * 4
                    extra = int(m == k+1)
                    change = m*(j+1) if j < 2 else 10*m
                    tables["omission"].append(dict(person=i, seed=z, candidate=v, omitted=op,
                        M1=centre + change + extra, M2=centre + 1 + change/2 + extra))
    return tables


def write_example(directory):
    directory.mkdir(exist_ok=False)
    for key, rows in example().items():
        with (directory / (key + ".csv")).open("x", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


def run(arguments=None):
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    modes.add_parser("example", help="Create artificial CSVs in a new directory").add_argument(
        "directory", type=Path)
    for key in ("matched", "omission", "demo"):
        item = modes.add_parser(key)
        if key != "demo":
            item.add_argument("directory", type=Path)
        if key == "matched":
            item.add_argument("--direct", action="store_true", help="Also compare direct.csv")
        if key == "omission":
            item.add_argument("--extend", action="store_true",
                              help="Replay pooled endpoints at 50,000 and 500,000 draws")
        item.add_argument("--draws", type=int, default=5000, help="Resamples, default 5000")
    args = parser.parse_args(arguments)
    try:
        if args.mode == "example":
            write_example(args.directory)
            return
        if args.draws < 1:
            raise ValueError("Draw count must be positive")
        if args.mode == "demo":
            toy = example()
            people = roster(toy["people"])
            output = list(matched(people, toy["matched"], args.draws, toy["direct"]))
            output.extend(omission(people, toy["omission"], args.draws))
        else:
            people = roster(records(args.directory, "people"))
            rows = records(args.directory, args.mode)
            if args.mode == "matched":
                direct = records(args.directory, "direct") if args.direct else None
                output = list(matched(people, rows, args.draws, direct))
            else:
                output = list(omission(people, rows, args.draws, args.extend))
    except (csv.Error, ValueError, FloatingPointError) as exc:
        parser.error(str(exc))
    except OSError:
        parser.error("Cannot access input files or create a new example directory")
    # Emit no partial table on an invalid input.
    writer = csv.DictWriter(sys.stdout, fieldnames=list(output[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(output)


if __name__ == "__main__":
    run()
