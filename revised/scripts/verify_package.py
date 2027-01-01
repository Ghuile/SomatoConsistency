"""Verify a clean reader, rebuild the four included displays and compare exact bytes."""
import argparse
from decimal import Decimal as D
from hashlib import sha256
from os.path import abspath
from pathlib import Path, PurePosixPath
import re
from xml.etree import ElementTree as ET

from evidence import ROOT, check
from print_displays import build
from reproduce_tables import signed, tables
from result_index import index
from score_interaction import worked_report


def inventory():
    manifest = ROOT / 'MANIFEST.sha256'
    if manifest.is_symlink() or not manifest.is_file():
        raise ValueError('Expected an ordinary manifest')
    entries = {}
    for line in manifest.read_text('utf-8').splitlines():
        digest, name = line.split('  ', 1)
        p = PurePosixPath(name)
        if (not re.fullmatch('[0-9a-f]{64}', digest) or not p.parts
                or p.as_posix() != name or p.is_absolute() or '..' in p.parts
                or ':' in name or '\\' in name or name.casefold() == 'manifest.sha256'
                or name.casefold() in {x.casefold() for x in entries}):
            raise ValueError('Invalid manifest entry')
        entries[name] = digest
    folders = {str(p) for k in entries for p in PurePosixPath(k).parents if str(p) != '.'}
    found = {}
    pending = [ROOT]
    while pending:
        for item in pending.pop().iterdir():
            key = item.relative_to(ROOT).as_posix()
            if item.is_symlink() or item.is_junction():
                raise ValueError('Unexpected link')
            if item.is_dir() and key in folders:
                pending.append(item)
            elif item.is_file():
                if item != manifest:
                    found[key] = sha256(item.read_bytes()).hexdigest()
            else:
                raise ValueError('Unexpected directory or special file')
    if not entries or entries != found:
        raise ValueError('Inventory mismatch. Start with a fresh extraction.')
    return len(entries)


def svg(raw, height):
    root = ET.fromstring(raw)
    assert root.tag == '{http://www.w3.org/2000/svg}svg'
    assert root.get('viewBox') == f'0 0 345 {height}'
    for e in root.iter():
        assert e.tag.split('}')[-1] in {'svg', 'rect', 'line', 'polygon', 'text'}
        assert not any('href' in k or k.startswith('on') for k in e.attrib)
    return list(root)


def graphics(files, scores):
    routes = svg(files['routes.svg'], 192)
    text = ' '.join(' '.join(e.text.split()) for e in routes if e.text)
    for phrase in ('Direct route', 'Synthetic route', 'shared pool of 1,000 adults.',
                   'Initial study Visual predictions were frozen before DXA linkage.',
                   'Retrospective Matched and omission analyses reused the same 300 adults '
                   'after the initial results were known.',
                   '300 original fits / 294 families / 283 complete families'):
        assert phrase in text, phrase
    elems = svg(files['scoring.svg'], 146)
    labels = [e for e in elems if e.tag.endswith('}text')]
    lines = [e for e in elems if e.tag.endswith('}line')]
    points = [e for e in elems if e.tag.endswith('}polygon')]
    ticks = {e.text: D(e.get('x')) for e in labels if e.get('y') == '126'}
    assert list(ticks) == ['−0.25', '−0.10', '0', '+0.10', '+0.25']
    zero = ticks['0']
    scale = (ticks['+0.25'] - ticks['−0.25']) * 2
    assert zero == 202 and scale == 372
    for label, x in ticks.items():
        assert (x - zero) / scale == D(label.replace('−', '-'))
    assert [x.text for x in labels[:5]] == [
        'Per-fit MAE', 'n', 'Lower with M2', 'Lower with M1', 'M2 − M1']
    rows = [('original300', 'Original fit'), ('original294', 'Original fit'),
            ('member', 'Member (A)'), ('centre', 'Mean (B)')]
    for j, ((key, label), marker) in enumerate(zip(rows, points, strict=True)):
        y = 31 + 24*j
        row = scores[key]
        assert [e.text for e in labels if D(e.get('y')) == y + D('3.5')] == [
            label, row['people'], signed(row['estimate'])]
        bar, = [e for e in lines if D(e.get('y1')) == y == D(e.get('y2'))]
        vertices = [tuple(map(D, p.split(','))) for p in marker.get('points').split()]
        assert len(vertices) == 4 and sum(v[1] for v in vertices) == 4*y
        centre = sum(v[0] for v in vertices) / 4
        low, high = D(bar.get('x1')), D(bar.get('x2'))
        for edge in (low, high):
            assert any(D(e.get('x1')) == D(e.get('x2')) == edge and
                       D(e.get('y1')) == y-4 and D(e.get('y2')) == y+4 for e in lines)
        assert [((x-zero)/scale) for x in (centre, low, high)] == [
            round(D(row[f]), 3) for f in ('estimate', 'lower', 'upper')]


def verify(output=None):
    if not __debug__:
        raise RuntimeError('Assertions must be enabled')
    count = inventory()
    scores = check()
    for filename, text in (('interaction.md', worked_report()), ('results.md', index(scores))):
        if text.encode('utf-8') != (ROOT / 'docs' / filename).read_bytes():
            raise ValueError('Regenerated report differs for ' + filename)
    csv_files = tables(scores)
    files = build(csv_files['Table_01.csv'], csv_files['Table_02.csv'])
    assert set(files) == {'routes.svg', 'scoring.svg', *csv_files}
    graphics(files, scores)
    for name, data in sorted(files.items()):
        if data != (ROOT / 'print' / name).read_bytes():
            raise ValueError('Rebuilt bytes differ for ' + name)
        print(sha256(data).hexdigest(), name)
    if output is not None:
        # On Windows a missing leaf can leave ".." in Path.resolve().
        folder = Path(abspath(output)).resolve()
        if folder.is_relative_to(ROOT.parent) or folder.exists():
            raise ValueError('Use a new output directory outside the repository')
        folder.mkdir(parents=True, exist_ok=False)
        for name, data in files.items():
            with (folder / name).open('xb') as result:
                result.write(data)
            assert (folder / name).read_bytes() == data
    print(f'PASS. {count} files plus manifest. Checked {len(scores)} contrasts, '
          'the seed calculation, result index, two tables, chronology, four plotted estimates and eight limits.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, help='Optional new directory outside the repository')
    verify(parser.parse_args().output)

