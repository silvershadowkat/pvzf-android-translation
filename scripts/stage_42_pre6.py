"""Stage reviewed pre6 display aliases over a hash-pinned pre5 edition.

No Unity objects, parser identifiers or gameplay logic change. Correct eight
guarded display literals and compact superseded trailing literal blocks.
"""
import argparse
import hashlib
import json
import re
import zipfile
from pathlib import Path

from build_42_pre6 import BASES, META
from migrate_version_text import same_arguments
from build_metadata_translation import parse_metadata, build_metadata
from protected_metadata import PROTECTED_METADATA_STRINGS, verify_metadata
from compact_metadata_tail import compact_metadata_tail

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--edition', choices=BASES, required=True)
    parser.add_argument('--base', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    with args.base.open('rb') as stream:
        base_hash = hashlib.file_digest(stream, 'sha256').hexdigest()
    assert base_hash == BASES[args.edition][0], 'Unreviewed source APK'
    review = json.loads((ROOT / 'assets/prerelease6-4.2-review.json').read_text('utf8'))
    with zipfile.ZipFile(args.base) as archive:
        dictionary = json.loads(archive.read('assets/english/translations.json'))
        metadata = archive.read(META)
    original_metadata = metadata
    layout, literals = parse_metadata(metadata)
    literal_bytes = [item.raw for item in literals]
    for row in review['metadata_display_corrections']:
        index = row['index']
        assert literals[index].text == row['before'], 'Display metadata changed; review required'
        assert row['source'] not in PROTECTED_METADATA_STRINGS
        assert same_arguments(row['source'], row['english'])
        literal_bytes[index] = row['english'].encode('utf8')
    metadata = compact_metadata_tail(build_metadata(metadata, layout, literal_bytes))
    assert [item.raw for item in parse_metadata(metadata)[1]] == literal_bytes
    verify_metadata(original_metadata, metadata)
    before = dict(dictionary['exact'])
    for source, target in review['exact'].items():
        assert source and target and same_arguments(source, target)
        assert not re.search('[\u3400-\u9fff]', target), source
        assert before.get(source) == review['expected_before'][source], 'Existing alias conflict'
    dictionary['exact'].update(review['exact'])
    for rule in reversed(review['regex']):
        assert rule not in dictionary['regex']
        dictionary['regex'].insert(0, rule)
    output = args.output
    output.mkdir(parents=True, exist_ok=True)
    raw = json.dumps(dictionary, ensure_ascii=False, separators=(',', ':')).encode('utf8')
    (output / 'translations.json').write_bytes(raw)
    (output / 'metadata.dat').write_bytes(metadata)
    report = dict(source_apk_sha256=base_hash,
        dictionary_sha256=hashlib.sha256(raw).hexdigest(),
        metadata_sha256=hashlib.sha256(metadata).hexdigest(),
        blooms_commit=review['blooms_commit'],
        new_or_changed_keys=[dict(source=k, before=before.get(k), after=v)
            for k, v in review['exact'].items() if before.get(k) != v],
        new_regex=review['regex'], display_metadata_corrections=review['metadata_display_corrections'],
        protected_metadata_verified=True, metadata_tail_compacted=True,
        unity_game_data_unchanged=True)
    (output / 'stage-report.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n', 'utf8')
    print(json.dumps({k: report[k] for k in
        ('source_apk_sha256', 'dictionary_sha256', 'metadata_sha256')}))


if __name__ == '__main__':
    main()
