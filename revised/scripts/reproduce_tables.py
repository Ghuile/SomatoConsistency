"""Render the two numbered tables directly from aggregate scores."""
import csv
from decimal import Decimal
from io import StringIO
from evidence import ROOT, check

PER_FIT = (
    ('range', 'Prediction range'),
    ('original300', 'Original fit MAE'),
    ('original294', 'Original fit MAE'),
    ('member', 'Member MAE (A)'),
    ('centre', 'MAE of mean (B)'),
    ('interaction', 'Averaging gain (A − B)'),
    ('centre_mse', 'MSE of mean (pp²)'),
    ('variance', 'Family variance (pp²)'),
    ('member_mse', 'Member MSE (pp²)'),
)
FIXED = (('fixed_original', 'Original fit MAE'), ('fixed_member', 'Member MAE (A)'))
OMISSION = (
    ('withheld', 'Shift, operation withheld'),
    ('represented', 'Shift, operation represented'),
    ('extra', 'Extra shift with omission'),
    ('omission300', 'Original fit MAE, all'),
    ('omission283', 'Original fit MAE, complete'),
)


def signed(value, digits=3):
    return f'{Decimal(value):+.{digits}f}'.replace('-', '−')


def render(scores, groups):
    text = StringIO(newline='')
    writer = csv.writer(text, lineterminator='\n')
    for title, series, columns, reference in groups:
        writer.writerow([title, 'n', *columns, f'M2 − {reference} [95% interval]'])
        for key, label in series:
            row = scores[key]
            assert row['contrast'] == 'M2 minus ' + reference
            data = []
            for col in columns:
                value = row['direct' if col == 'Direct' else col]
                assert value
                data.append(format(Decimal(value), '.3f'))
            lo = signed(row['lower'], 6 if key in ('omission300', 'omission283') else 3)
            effect = signed(row['estimate'])
            hi = signed(row['upper'])
            writer.writerow([label, row['people'], *data, f'{effect} [{lo}, {hi}]'])
    return text.getvalue().encode('utf-8')


def tables(scores):
    return {
        'Table_01.csv': render(scores, [
            ('Per fit', PER_FIT, ('M0', 'M1', 'M2'), 'M1'),
            ('Fixed ensemble', FIXED, ('Direct', 'M1', 'M2'), 'direct')]),
        'Table_02.csv': render(scores, [('Endpoint', OMISSION, ('M1', 'M2'), 'M1')])
    }


if __name__ == '__main__':
    for name, data in tables(check()).items():
        assert (ROOT / 'print' / name).read_bytes() == data, name
        print('MATCH', name)

