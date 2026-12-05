"""Resize the reviewed transparent 3.0.1 artwork to original launcher densities."""
import argparse
import hashlib
import json
from pathlib import Path
from PIL import Image


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source', type=Path, required=True)
    p.add_argument('--work', type=Path, required=True)
    args = p.parse_args()
    image = Image.open(args.source).convert('RGBA')
    assert image.width == image.height and image.getextrema()[3][0] == 0
    folder = args.work / 'icons'
    folder.mkdir(parents=True, exist_ok=True)
    rows = []
    for name, size in {'Ut': 36, 'W5': 48, 'YA': 72, 'l4': 96, 'Iw': 144, 'oj': 192}.items():
        output = folder / (name + '.png')
        image.resize((size, size), Image.Resampling.LANCZOS).save(output, optimize=True)
        check = Image.open(output)
        assert check.size == (size, size) and check.mode == 'RGBA'
        rows.append(dict(entry='res/' + output.name, size=size,
                         sha256=hashlib.sha256(output.read_bytes()).hexdigest()))
    report = dict(source_sha256=hashlib.sha256(args.source.read_bytes()).hexdigest(),
                  source_asset='assets/artwork-3.0.1/icon/' + args.source.name,
                  generated_artwork=True, alpha_preserved=True, launcher_resources=rows)
    (args.work / 'icon-audit.json').write_text(json.dumps(report, indent=2), encoding='utf8')
    print('Prepared all six original launcher densities.')


if __name__ == '__main__': main()
