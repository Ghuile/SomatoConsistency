"""Internal arithmetic checks using only aggregate records."""
import csv
from decimal import Decimal
from math import isclose, isfinite
from pathlib import Path
from statistics import mean


ROOT = Path(__file__).resolve().parents[1]
OPERATIONS = ('abdominal_projection', 'torso_taper', 'gluteal_projection',
              'upper_lower_distribution')


def records(name):
    with (ROOT / name).open(encoding='utf-8', newline='') as f:
        rows = list(csv.DictReader(f))
    assert rows and all(None not in r and None not in r.values() for r in rows)
    return rows


def close(actual, expected):
    assert isclose(float(actual), float(expected), rel_tol=0, abs_tol=2e-11)


def check():
    if not __debug__:
        raise RuntimeError('Run with assertions enabled')
    mapping = records('docs/endpoints.csv')
    index = {r['key']: r for r in mapping}
    assert len(index) == len(mapping) == 37
    assert [r['key'] for r in mapping if 'Figure 3' in r['destination']] == [
        'original300', 'original294', 'member', 'centre']
    values = {}
    for filename in ('estimates', 'interaction', 'diagnostics', 'historical'):
        source = 'data/' + filename + '.csv'
        for row in records(source):
            key = row['key']
            assert key not in values
            meta = index[key]
            assert all(meta.values()) and meta['input'] == source
            assert all(row[k] == meta[k] for k in ('people', 'unit', 'contrast'))
            assert meta['rng'] == 'PCG64' and meta['quantile'] == 'linear 0.025 0.975'
            assert meta['draws'] == (key.split('_')[-1] if key.startswith('omission')
                                     and '_' in key else '5000')
            assert meta['fits_per_method'] == ('10' if meta['analysis_id'] ==
                                                'SC-DIRECTION-REPLICATION-01-v1' else '3')
            v = {k: float(row[k]) for k in ('lower', 'estimate', 'upper')}
            assert all(map(isfinite, v.values()))
            assert v['lower'] <= v['estimate'] <= v['upper']
            values[key] = row
            if filename == 'diagnostics':
                # Diagnostic levels are retained only to three decimals.
                assert abs(float(row['second']) - float(row['first']) - v['estimate']) < .00151
            elif row['unit'] != '%' and key != 'range283':
                left, right = row['contrast'].split(' minus ')
                close(float(row[left]) - float(row[right]), v['estimate'])
    assert values.keys() == index.keys()
    def num(key, field='estimate'):
        return float(values[key][field])
    for field in ('M0', 'M1', 'M2', 'estimate'):
        close(num('member', field) - num('centre', field), num('interaction', field))
        close(num('centre_mse', field) + num('variance', field), num('member_mse', field))
    for field in ('M1', 'M2', 'estimate'):
        close(num('withheld', field) - num('represented', field), num('extra', field))
        close(mean(num(k, field) for k in OPERATIONS), num('extra', field))
    for key in ('withheld', 'represented'):
        close(100 * (1 - num(key, 'M2') / num(key, 'M1')), num(key + '_percent'))
    for field in ('direct', 'M0', 'M1', 'M2'):
        close(num('fixed_original', field), num('fixed_visual', field))
    close(num('historical_multiview', 'direct'), num('fixed_original', 'direct'))
    assert [round(num('historical_multiview', k), 4) for k in ('estimate', 'lower', 'upper')] == [
        -.0007, -.0814, .0801]
    assert values['absolute_subset_slope']['people'] == '65'
    assert round(100 * (1 - num('range', 'M2') / num('range', 'M1')), 1) == 53.0
    assert round(num('interaction'), 3) == -.199
    assert round(num('member'), 3) - round(num('centre'), 3) != round(num('interaction'), 3)
    for n, sign in [('300', 1), ('283', -1)]:
        key = 'omission' + n
        assert 0 < sign * num(key, 'lower') < .0005
        for count in ('50000', '500000'):
            ext = key + '_' + count
            assert sign * num(ext, 'lower') < 0
            close(num(ext), num(key))
    seeds = records('data/seed_means.csv')
    assert [r['seed'] for r in seeds] == ['1729', '2718', '3141']
    assert all(float(r['original300']) > 0 for r in seeds)
    for r in seeds:
        close(float(r['member']) - float(r['centre']), r['interaction'])
    for key in ('member', 'centre', 'interaction', 'original300'):
        close(mean(float(r[key]) for r in seeds), num(key))
    design = records('data/design.csv')
    d = {(r['measure'], r['group']): Decimal(r['value']) for r in design}
    assert len(d) == len(design) == 60
    cycle = '2017–18'
    assert (d['age eligible', cycle] - d['missing target', cycle]
            - d['scan exclusions', cycle] - d['anthropometry exclusions', cycle]
            == d['eligible', cycle] == 1932)
    assert d['eligible families', 'training'] + d['eligible families', 'validation'] == 389
    assert d['singletons', 'refit'] == 611 and d['Active penalty batches', '3 paired seeds'] == 2111
    assert sum(d['Crossing reduction', k] for k in ('<25', '25–<30', '≥30')) == 180
    assert d['reduced', 'evaluation'] == 180 and d['clean', 'evaluation'] == 1
    assert d['complete', 'evaluation'] + d['partial families', 'evaluation'] == 294
    assert d['families', 'evaluation'] + d['unsupported', 'evaluation'] == 300
    samples = records('data/samples.csv')
    assert [int(x['n']) for x in samples] == [1000, 200, 200, 300, 294, 283]
    article = (ROOT / 'docs/design.md').read_text(encoding='utf-8')
    for sample in samples:
        fields = list(sample.values())
        fields[1] = format(int(fields[1]), ',')
        assert '| ' + ' | '.join(fields) + ' |' in article
    return values


if __name__ == '__main__':
    print(f'PASS. Checked {len(check())} paired contrasts and descriptive summaries.')

