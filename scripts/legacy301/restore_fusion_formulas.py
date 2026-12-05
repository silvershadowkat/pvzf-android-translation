"""Restore original 3.0.1 catalog recipes omitted by the historical English data.

Use plant IDs and ingredient-name tokens. Never translate a whole recipe via
the display dictionary: some such keys contain challenge/unlock messages.
"""
import argparse
import collections
import copy
import hashlib
import json
from pathlib import Path
import re

RECIPE = re.compile(r'<color=[^>]+>(融合配方|转换配方)[：:]</color>\s*<color=[^>]+>(.*?)</color>', re.S)


def plain(text):
    return re.sub('<[^>]+>', '', text).replace('\r', '').replace('\n', ' ').strip()


def restore(original, english, dictionary):
    source = {row['seedType']: row for row in original['plants']}
    target = {row['seedType']: row for row in english['plants']}
    assert len(source) == len(original['plants']) == 464
    assert len(target) == len(english['plants']) == 464 and source.keys() == target.keys()
    names = collections.defaultdict(set)
    for idx, row in source.items(): names[row['name']].add(plain(target[idx]['name']))
    assert all(len(values) == 1 for values in names.values()), 'Ambiguous ingredient name'
    lexicon = {key: next(iter(values)) for key, values in names.items()}
    # Only reviewed ingredient names from the packaged dictionary may serve as
    # aliases, and only if their targets are short names, not display messages.
    for name in dictionary['recipe_names']:
        value = dictionary['exact'].get(name)
        if name not in lexicon and value and len(plain(value)) < 70 and not any(x in value for x in ['\n', '+', "haven't", 'Unlock']):
            lexicon[name] = plain(value)
    for name in ['铁桶', '橄榄帽', '玩偶匣', '矿工镐', '时空碎片']:
        lexicon[name] = dictionary['exact'][name]
    # Same-version catalog names and literal source qualifiers/items. The two
    # fragments come from the correspondingly named zombies, not new plants.
    lexicon.update({'金卷心菜': plain(target[1135]['name']),
                    '机械保龄球碎片': 'Mecha-nut Zombie Fragment',
                    '超级机械保龄球碎片': 'Giga Mecha-nut Zombie Fragment',
                    '铲除': 'Shovel', '（底座）': ' (Base)',
                    '或其卡片/肥料': ' or its seed packet/fertilizer'})
    matcher = re.compile('|'.join(re.escape(k) for k in sorted(lexicon, key=len, reverse=True)))
    result = copy.deepcopy(english); rows = {row['seedType']: row for row in result['plants']}
    report = []; without = []; counts = collections.Counter()
    for idx, row in source.items():
        matches = list(RECIPE.finditer(row['info']))
        if not matches:
            assert not re.search('(?:融合|转换)配方[：:]', row['info']), idx
            without.append(idx); continue
        assert len(matches) == 1, idx
        kind, formula = matches[0].groups(); formula = formula.strip()
        value = matcher.sub(lambda m: lexicon[m[0]], formula)
        assert not re.search('[\u3400-\u9fff]', value), (idx, formula, value)
        # Preserve all ingredient order, operators, counts and upgrade notes.
        value = re.sub(r'(?<=\w)x(?=\d)', '×', value)
        value = value.replace('+', ' + ').replace('∞', ' ∞ ').replace('←→', ' ←→ ')
        value = re.sub(' +', ' ', value).strip()
        heading = 'Fusion Recipe' if kind == '融合配方' else 'Conversion Recipe'
        block = '<color=black>' + heading + ': </color><color=#8B0000>' + value + '</color>'
        info = target[idx]['info']
        # Idempotent, without removing any existing translated description text.
        if block in info:
            assert info.count(block) == 1
            updated = info
        else:
            assert 'Fusion Recipe:' not in info and 'Conversion Recipe:' not in info, idx
            boundary = info.find('\n\n')
            updated = info[:boundary] + '\n\n' + block + info[boundary:] if boundary >= 0 else block + '\n\n' + info
        rows[idx]['info'] = updated; counts[heading] += 1
        if updated != info:
            remainder = updated.replace(block, '', 1)
            expected = info[:boundary] + '\n\n' + info[boundary:] if boundary >= 0 else '\n\n' + info
            assert remainder == expected, idx
        report.append(dict(id=idx, name=target[idx]['name'], kind=heading, source=formula, english=value, block=block))
    assert counts == {'Fusion Recipe': 339, 'Conversion Recipe': 20}, counts
    for idx, row in rows.items():
        assert {k: v for k, v in row.items() if k != 'info'} == {k: v for k, v in target[idx].items() if k != 'info'}
        if idx in without: assert row == target[idx]
    return result, dict(catalog_entries=464, fusion_recipes=339, conversion_recipes=20,
                       no_source_recipe=len(without), unchanged_without_source_recipe=without,
                       recipes=report, lexicon=lexicon)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ['original', 'english', 'dictionary', 'output', 'report']:
        parser.add_argument('--' + name, type=Path, required=True)
    args = parser.parse_args(); read = lambda p: json.loads(p.read_text(encoding='utf8'))
    result, report = restore(read(args.original), read(args.english), read(args.dictionary))
    again, _ = restore(read(args.original), result, read(args.dictionary)); assert again == result
    args.output.write_text(json.dumps(result, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    report.update(output_sha256=hashlib.sha256(args.output.read_bytes()).hexdigest(), idempotent=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    print('Verified:', report['fusion_recipes'], 'fusion +', report['conversion_recipes'], 'conversion recipes;',
          report['no_source_recipe'], 'entries without source recipes preserved')


if __name__ == '__main__': main()
