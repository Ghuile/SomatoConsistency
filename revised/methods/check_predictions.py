"""Reproduce the matched scoring contrasts from two authorised inputs, locally.

No training or inference. Only aggregate estimates and limits are printed.
Use the supplied seed-summary script for a check with no private inputs.
"""
import argparse
from collections import Counter
import csv
import json
from pathlib import Path

import numpy as np
from interaction import effects, summary

ROOT = Path(__file__).resolve().parents[1]
SEEDS = (1729, 2718, 3141)
METHODS = ('M1', 'M2')
KEYS = ('member', 'centre', 'interaction')
STREAM = 2026110111
DRAWS = 5000


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_pairs(predictions, design):
    people = design['participant_order']
    require(len(people) == len(set(people)) == 294, 'Unexpected roster')
    require(tuple(map(int, design['seed_order'])) == SEEDS, 'Unexpected seed order')
    members = {p: set() for p in people}
    residuals = {}
    targets = {}
    with predictions.open(encoding='utf-8-sig', newline='') as stream:
        for r in csv.DictReader(stream, strict=True):
            if r['eligible_family_member'] != '1' or r['condition'] == 'M0_exposure':
                continue
            require(r['protocol'] == 'matched_original_penalty', 'Unexpected protocol')
            p, m, s, j = r['source_participant_id'], r['condition'], int(r['seed']), r['variant_id']
            require(p in members and m in METHODS and s in SEEDS and j, 'Unexpected key')
            target, pred = float(r['dxa_bf_pp']), float(r['prediction_bf_pp'])
            require(np.isfinite(target) and np.isfinite(pred), 'Non-finite observation')
            require(targets.setdefault(p, target) == target, 'Inconsistent target within family')
            key = p, m, s, j
            require(key not in residuals, 'Duplicate cell')
            residuals[key] = pred - target
            members[p].add(j)
    require(Counter(map(len, members.values())) == {2: 1, 3: 2, 4: 8, 5: 283},
            'Family sizes do not match the study')
    require(len(residuals) == 1455 * 3 * 2, 'Incomplete pairing')
    return tuple([np.array([[residuals[p, m, s, j] for j in sorted(members[p])]
                            for s in SEEDS]) for p in people] for m in METHODS)


def replay(predictions, order):
    design = json.loads(order.read_bytes())['populations']['eligible_families']
    left, right = read_pairs(predictions, design)
    # Check that the actual ordered design is compatible with the saved draw stream.
    rng = np.random.Generator(np.random.PCG64(STREAM))
    require(rng.bit_generator.state == design['state_before_draws'], 'Initial generator state')
    for _ in range(DRAWS):
        rng.integers(len(left), size=len(left))
        rng.integers(len(SEEDS), size=len(SEEDS))
    require(rng.bit_generator.state == design['state_after_draws'], 'Terminal generator state')
    answer = summary(left, right, draws=DRAWS, stream=STREAM)
    require(np.allclose(effects(left, right), -effects(right, left), atol=2e-12, rtol=0),
            'Method direction check failed')
    saved = {}
    for name in ('estimates.csv', 'interaction.csv'):
        with (ROOT / 'data' / name).open(encoding='utf-8-sig', newline='') as data:
            for row in csv.DictReader(data):
                if row['key'] in KEYS:
                    require(row['key'] not in saved, 'Duplicate aggregate')
                    saved[row['key']] = row
    expected = np.array([[float(saved[k][field]) for k in KEYS]
                         for field in ('estimate', 'lower', 'upper')])
    require(np.allclose(answer, expected, atol=2e-11, rtol=0), 'Aggregate verification failed')
    return answer


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('predictions', type=Path, help='Authorised matched prediction CSV')
    cli.add_argument('order', type=Path, help='Authorised resampling order and state JSON')
    args = cli.parse_args()
    try:
        result = replay(args.predictions, args.order)
    except (KeyError, ValueError, TypeError, IndexError, csv.Error, OSError):
        raise SystemExit('Check the authorised files, design, alignment and aggregate values. No records shown.')
    print('M2 minus M1 (pp)       estimate       lower       upper')
    for key, values in zip(KEYS, result.T, strict=True):
        print(f'{key:18}', *(f'{v:+11.6f}' for v in values))
    print('PASS. Three contrasts and six limits matched for 294 families, three fits and 5,000 draws.')

