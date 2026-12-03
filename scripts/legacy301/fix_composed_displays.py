"""Repair source-reviewed line templates used inside composed 3.0.1 panels.

Run after the dictionary preparation/metadata passes. This changes display data
only. The renderer, matching restrictions, gameplay, and music stay untouched.
"""
import argparse
import collections
import hashlib
import json
import re
from pathlib import Path


def repair(data):
    data = json.loads(json.dumps(data))
    additions = []
    aliases = collections.defaultdict(set)
    for source, target in data['exact'].items():
        key = source.strip('\r\n')
        if key and key != source and not re.search('[\r\n]', key):
            aliases[key].add(target.strip('\r\n'))
    for key, targets in aliases.items():
        if key not in data['exact'] and len(targets) == 1:
            target = next(iter(targets))
            data['exact'][key] = target
            additions.append(dict(kind='exact', source=key, target=target))

    # re.escape encodes a literal LF as backslash + LF. Only remove literal
    # boundary terminators, never the escaped n inside a capture restriction.
    rules = []
    existing = {a for a, _ in data['regex']}
    for source, target in data['regex']:
        if not source.startswith('^') or not source.endswith('$'):
            continue
        body = source[1:-1]
        original = body
        while body.startswith(('\\\r', '\\\n', '\r', '\n')):
            body = body[2:] if body.startswith(('\\\r', '\\\n')) else body[1:]
        while body.endswith(('\\\r', '\\\n', '\r', '\n')):
            body = body[:-2] if body.endswith(('\\\r', '\\\n')) else body[:-1]
        key = '^' + body + '$'
        if body != original and not re.search('[\r\n]', body) and key not in existing:
            replacement = target.strip('\r\n')
            rules.append([key, replacement]); existing.add(key)
            additions.append(dict(kind='regex', source=key, target=replacement))

    # These actual stat templates have color arguments, not numeric arguments.
    # Preserve tags, decimals, and percentages, and accept only a bounded color
    # token. Final Hit accepts a known translated name or a plain English name;
    # the existing reviewedTemplate guard rejects unrecognized CJK captures.
    number = r'([0-9.+-]+)'
    color = r'([#A-Za-z0-9]{1,32})'
    typed = [
        [r'^射速：<color=' + color + '>' + number + r'</color><color=' + color + r'>\(\+' + number + r'%\)</color>$',
         'Attack/Prod CD: <color={0}>{1}</color><color={2}>(+{3}%)</color>'],
        [r'^攻击力：<color=' + color + '>' + number + r'</color><color=' + color + r'>\(\+' + number + r'%\)</color>$',
         'Attack Damage: <color={0}>{1}</color><color={2}>(+{3}%)</color>'],
        [r'^射速：' + number + r'\(\+' + number + r'%\)$', 'Attack/Prod CD: {0}(+{1}%)'],
        [r'^最后一击：([^\r\n]{1,160})$', 'Final Hit: {0}'],
        [r'^当前波数：' + number + '/' + number + '$', 'Current Wave: {0}/{1}'],
    ]
    # Leading-LF fragments use the same composition fallback. These nine
    # source-defined modifier, cooldown, and garden/equipment fields had exact
    # format strings but lacked rules for the formatted values.
    for template in ['该词条已拥有{0}个', '不死：{0}秒', '冷却：{0}秒', '参考价值：{0}',
                     '成长值：{0}', '植物品质：{0}', '生长阶段：{0}', '等级：{0}', '耐久：{0}/{1}']:
        matches = list(re.finditer(r'\{(\d+)\}', template))
        assert [int(m[1]) for m in matches] == list(range(len(matches)))
        capture = r'([^\r\n]{1,160})' if template.startswith(('植物品质', '生长阶段')) else number
        pos = 0; pattern = '^'
        for match in matches:
            pattern += re.escape(template[pos:match.start()]) + capture; pos = match.end()
        pattern += re.escape(template[pos:]) + '$'
        typed.append([pattern, data['exact'][template]])
    for pattern, replacement in typed:
        # Give typed stat rules precedence even when a broad inherited rule
        # could consume its full line with an LF. Keep the caller's terminator.
        count = re.compile(pattern).groups
        rule = [pattern[:-1] + r'(\r?\n)?$', replacement + '{' + str(count) + '}']
        if rule[0] not in existing:
            rules.insert(0, rule); existing.add(rule[0])
            additions.append(dict(kind='typed-regex', source=rule[0], target=rule[1]))

    retained = []
    removed = []
    corrected = []
    for source, target in data['regex']:
        # Six legacy monolithic result layouts call Chlorophyll "Plant Food".
        # Canonical component lines now cover all six and trailing-LF/CRLF
        # variants without retaining duplicate full-panel rules.
        if source.startswith('第(') and '通关用时：' in source and '产出叶绿素总计：' in source:
            removed.append(source)
            continue
        # Two historical Odyssey completion rules double-escaped regex tokens.
        # Restrict this correction to their reviewed literal completion suffix.
        if source.startswith('^生存') and source.endswith('轮已经完成'):
            fixed = source.replace(r'\\d', r'\d').replace(r'\\s', r'\s')
            if fixed != source:
                corrected.append(dict(source=source, target=fixed))
                source = fixed
        retained.append([source, target])
    data['regex'] = rules + retained
    return data, dict(additions=additions, obsolete_result_rules=removed,
                      corrected_odyssey_rules=corrected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    data, report = repair(json.loads(args.input.read_text(encoding='utf8')))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(data, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    report.update(input_sha256=hashlib.sha256(args.input.read_bytes()).hexdigest(),
                  output_sha256=hashlib.sha256(args.output.read_bytes()).hexdigest(),
                  exact_entries=len(data['exact']), regex_rules=len(data['regex']))
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    print('Composition aliases:', len(report['additions']), 'obsolete rules removed:', len(report['obsolete_result_rules']),
          'Odyssey rules corrected:', len(report['corrected_odyssey_rules']))


if __name__ == '__main__':
    main()
