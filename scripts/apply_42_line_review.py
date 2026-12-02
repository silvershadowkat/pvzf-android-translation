"""Apply source-guarded complete-line aliases to a staged display dictionary.

Dictionary only. No metadata, runtime, gameplay data, APK, install or publication.
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dictionary', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    review = json.loads((ROOT / 'assets/odyssey-4.2-line-review.json').read_text('utf8'))
    data = json.loads(args.dictionary.read_text('utf8'))
    assert len(review['provenance']) == len(review['exact'])
    for row in review['provenance']:
        source, target = row['source'], row['target']
        assert source and source == source.strip() and '\n' not in source
        assert review['exact'][source] == target
        assert source not in data['exact'] or data['exact'][source] == target
        for previous in row['existing']:
            assert previous['source'].strip() == source
            assert previous['target'].strip() == target
            assert data['exact'][previous['source']] == previous['target'], 'Upstream text changed; review required'
    data['exact'].update(review['exact'])
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), 'utf8')
    print(f"Applied {len(review['exact'])} reviewed complete-line aliases")


if __name__ == '__main__':
    main()
