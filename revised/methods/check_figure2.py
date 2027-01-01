"""Check the existing Figure 2 in memory. Never write, extract or redraw a panel."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZipFile, BadZipFile

PNG = '4207189a19faf7f243162d20e77dc55419187eea4e13a53ef445924aef62390a'
RGB = 'feef0ad921f31314fb73aabf4a990b63807548ab9bc75e2a2873fa587cdf931f'
SHAPE = (1725, 735)


def check(path):
    """Check one existing authorised copy of the illustration."""
    suffix = path.suffix.lower()
    if suffix == '.pdf':
        # The PDF re-encodes the raster. Compare decoded samples in RGB order.
        try:
            from pypdf import PdfReader
            from PIL import Image  # noqa: F401
        except ImportError:
            raise SystemExit('For a PDF, install pypdf and Pillow or use the Word file.')
        paper = PdfReader(path, strict=True)
        if len(paper.pages) < 5:
            return False
        for image in paper.pages[4].images:
            if image.image.size == SHAPE:
                raw = image.image.convert('RGB').tobytes()
                if hashlib.sha256(raw).hexdigest() == RGB:
                    return True
        return False
    if suffix == '.png':
        return path.stat().st_size == 189473 and hashlib.sha256(path.read_bytes()).hexdigest() == PNG
    if suffix not in {'.docx', '.zip'}:
        return False
    with ZipFile(path) as archive:
        for member in archive.infolist():
            name = member.filename
            expected = (name.startswith('word/media/') and name.endswith('.png')
                        if suffix == '.docx' else name == 'Figures/geometry.png')
            if expected and member.file_size == 189473 and not member.flag_bits & 1:
                if hashlib.sha256(archive.read(member)).hexdigest() == PNG:
                    return True
    return False


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file', type=Path, help='Published-size PDF, Word file, typesetting source ZIP or finished PNG')
    args = parser.parse_args()
    try:
        matches = check(args.file)
    except (OSError, BadZipFile, ValueError):
        raise SystemExit('Could not read the supplied document or illustration.')
    if not matches:
        raise SystemExit('The supplied file does not contain the expected Figure 2 panel.')
    print('PASS. Figure 2 matches the 1725 by 735 pixel illustration. No images written.')

