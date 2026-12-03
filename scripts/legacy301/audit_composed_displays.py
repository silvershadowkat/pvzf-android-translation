"""Exercise the real Java renderer on assembled results and split stat lines."""
import argparse
import base64
import hashlib
import json
import re
import subprocess
from pathlib import Path


def fixtures(data):
    cases = []
    # The reported screen plus all source-defined reward branches, not a fixed
    # screenshot replacement. Newlines belong to the caller's panel builder.
    for mode, reward in [('', ''), ('困难模式产出：450', 'Hard Mode reward: 450'),
                         ('极限模式产出：450', 'Extreme Mode reward: 450')]:
        for first in [False, True]:
            source = ['第15关', '通关用时：0分56秒', '杀敌数量：13', '关卡叶绿素产出：450']
            target = ['Level 15', 'Clear time: 0m 56s', 'Zombies defeated: 13', 'Stage Chlorophyll reward: 450']
            if mode:
                source.append(mode); target.append(reward)
            if first:
                source += ['首胜产出：450', '剩余小推车数量：5，获得叶绿素：250']
                target += ['First-clear reward: 450', 'Mowers left: 5; Chlorophyll earned: 250']
            else:
                source += ['非首胜无额外产出']; target += ['No extra reward for repeat clears']
            source += ['产出叶绿素总计：900']; target += ['Total Chlorophyll earned: 900']
            for newline in ['\n', '\r\n']:
                for ending in ['', newline]:
                    cases.append(('results', newline.join(source) + ending, newline.join(target) + ending))
    # Actual single-line metadata templates, with real color arguments instead
    # of pretending that every String.Format argument is numeric.
    names = ['【普通】', '【究极】', '【超级】', '当前波数：{0}/{1}',
             '植物限制：{0}/{1}', '超级限制：{0}/{1}', '当前up植物：', '当前数据：',
             '非首胜无额外产出', '射速：{0:F2}(+{1:F0}%)',
             '射速：<color={0}>{1:F2}</color><color={2}>(+{3:F0}%)</color>',
             '攻击力：<color={0}>{1}</color><color={2}>(+{3:F0}%)</color>']
    outputs = ['[Basic]', '[Ultimate]', '[Super]', 'Current Wave: 11/22',
               'Plant limit: 11/22', 'Super limit: 11/22', 'Current Featured Plant:', 'Current Stats:',
               'No extra reward for repeat clears', 'Attack/Prod CD: 1.25(+30%)',
               'Attack/Prod CD: <color=#FFFFFF>1.25</color><color=green>(+30%)</color>',
               'Attack Damage: <color=#FFFFFF>1.25</color><color=green>(+30%)</color>']
    for source, target in zip(names, outputs):
        color = '<color=' in source
        values = ['#FFFFFF', '1.25', 'green', '30'] if color else ['1.25', '30'] if 'F2' in source else ['11', '22']
        source = re.sub(r'\{(\d+)(?::[^{}]+)?\}', lambda m: values[int(m[1])], source)
        for ending in ['', '\n', '\r\n']:
            cases.append(('split-stats', source + ending, target + ending))
    for source, target in [('最后一击：Peashooter', 'Final Hit: Peashooter'),
                           ('最后一击：豌豆射手', 'Final Hit: ' + data['exact']['豌豆射手']),
                           ('生存模式：旅行 12轮已经完成', 'Odyssey: Classic | 12 Rounds Completed')]:
        for ending in ['', '\n', '\r\n']:
            cases.append(('name-or-completion', source + ending, target + ending))
    lines = [
        ('属性倒计速率：125%', 'Ability CD Speed: 125%'),
        ('幸运一击伤害：250%', 'Crit Damage: 250%'),
        ('独立伤害增幅：30%', 'Independent Damage Buff: 30%'),
        ('属性倒计时：1.25秒', 'Ability CD: 1.25s'),
        ('幸运一击率：5%', 'Crit Chance: 5%'),
        ('伤害增幅：20%', 'Attack Damage Buff: 20%'),
        ('攻击间隔：0.5秒', 'Attack Interval: 0.5s'),
        ('攻速加成：100%', 'Attack Speed Buff: 100%'),
        ('生产间隔：24秒', 'Production CD: 24s'),
        ('敌方护甲：120', 'Enemy armor: 120'),
        ('光照等级：3', 'Lumos Level: 3'),
        ('属性计数：7', 'Attribute Count: 7'),
        ('磁力数量：4', 'Magnetic Links: 4'),
        ('诅咒任务：2/5', 'Curse objective: 2/5'),
        ('护盾量：25000', 'Shield Amount: 25000'),
        ('攻击力：60', 'Damage: 60'),
        ('赋能：5', 'Empowerment: 5'),
        ('查看拼图', 'View Puzzle'),
        ('该词条已拥有2个', 'This Modifier has already been upgraded 2 time(s).'),
        ('不死：3.5秒', 'Invulnerability: 3.5s'),
        ('冷却：1.25秒', 'Cooldown: 1.25s'),
        ('参考价值：1200', 'Value for Ref: 1200'),
        ('成长值：99', 'Growth Value: 99'),
        ('植物品质：5', 'Plant Quality: 5'),
        ('生长阶段：2', 'Growth Stage: 2'),
        ('等级：10', 'Level: 10'),
        ('耐久：250/300', 'Durability: 250/300'),
    ]
    compact_lf = {'属性倒计速率', '幸运一击伤害', '独立伤害增幅', '属性倒计时',
                  '幸运一击率', '伤害增幅', '攻击间隔', '攻速加成', '磁力数量', '护盾量'}
    for source, target in lines:
        for ending in ['', '\n', '\r\n']:
            # Existing standalone LF rules intentionally render these as compact
            # labels. Composed panels below must retain all their separators.
            tail = '' if ending == '\n' and source.split('：')[0] in compact_lf else ending
            cases.append(('live-stat-or-label', source + ending, target + tail))
    for newline in ['\n', '\r\n']:
        cases.append(('assembled-live-stats', newline.join(s for s, _ in lines) + newline,
                      newline.join(t for _, t in lines) + newline))
    for value in ['0', '9999999']:
        cases.append(('numeric-boundary', '杀敌数量：' + value, 'Zombies defeated: ' + value))
    for source in ['最后一击：未审核的新名字', '植物品质：未审核的新品质', '生长阶段：未审核的新阶段', '射速：未知', '杀敌数量：未知',
                   '内部_杀敌数量：13', 'not a display', '生存模式：旅行 \\ddd轮已经完成']:
        cases.append(('pass-through', source, source))
    return cases


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--dictionary', type=Path, required=True)
    p.add_argument('--work', type=Path, required=True)
    p.add_argument('--inputs', type=Path, help='Original display census, for all leading/trailing-newline metadata fragments')
    p.add_argument('--baseline', action='store_true', help='Report failures without asserting success')
    args = p.parse_args(); args.work.mkdir(parents=True, exist_ok=True)
    root = Path(__file__).resolve().parents[2]
    jdk = Path('C:/Program Files/Android/Android Studio/jbr')
    android = Path.home() / 'AppData/Local/Android/Sdk/platforms/android-35/android.jar'
    classes = args.work / 'classes'; classes.mkdir(exist_ok=True)
    sources = [root / 'runtime301/java/com/silvershadow/pvzf' / (n + '.java')
               for n in ['EnglishActivity', 'EnglishApplication', 'BoundedTextCache', 'RegexPrefix']]
    sources += [root / 'runtime301/tests/PayloadTranslationTest.java']
    subprocess.run([jdk / 'bin/javac.exe', '-encoding', 'UTF-8', '-cp', android, '-d', classes, *sources], check=True, timeout=60)
    data = json.loads(args.dictionary.read_text(encoding='utf8')); cases = fixtures(data)
    metadata_cases = 0
    if args.inputs:
        for row in json.loads(args.inputs.read_text(encoding='utf8')):
            source = row['text']; trimmed = source.strip('\r\n')
            if row['kind'] != 'Metadata' or not re.search('[\u3400-\u9fff]', source): continue
            if source == trimmed or re.search('[\r\n]', trimmed): continue
            values = ['#FFFFFF', '1.25', 'green', '30'] if '<color=' in trimmed else ['11', '22', '33', '44']
            if trimmed.startswith('最后一击：'): values = ['Peashooter']
            formatted = re.sub(r'\{(\d+)(?::[^{}]+)?\}', lambda m: values[int(m[1])], trimmed)
            cases.append(('metadata-boundary', formatted, None)); metadata_cases += 1
    enc = lambda s: base64.b64encode(s.encode()).decode()
    rows = ['E\t' + enc(k) + '\t' + enc(v) for k, v in data['exact'].items()]
    rows += ['N\t' + enc(v) for v in data['recipe_names']] + ['H\t' + enc(v) for v in data.get('heading_names', [])]
    rows += ['R\t' + enc(k) + '\t' + enc(v) for k, v in data['regex']]
    rows += ['T\t' + enc(s) for _, s, _ in cases]
    (args.work / 'fixtures.tsv').write_text('\n'.join(rows) + '\n', encoding='utf8')
    subprocess.run([jdk / 'bin/java.exe', '-XX:ActiveProcessorCount=2', '-Xmx384m', '-cp', str(classes) + ';' + str(android),
                    'PayloadTranslationTest', args.work / 'fixtures.tsv', args.work / 'rendered.tsv'], check=True, timeout=120)
    actual = [base64.b64decode(x).decode() for x in (args.work / 'rendered.tsv').read_text().splitlines()]
    assert len(actual) == len(cases)
    failed = [dict(kind=k, source=s, expected=t, actual=a) for (k, s, t), a in zip(cases, actual)
              if (a != t if t is not None else bool(re.search('[\u3400-\u9fff]', a)))]
    report = dict(fixtures=len(cases), source_metadata_boundary_fragments=metadata_cases, failures=failed, dictionary_sha256=hashlib.sha256(args.dictionary.read_bytes()).hexdigest(),
                  java_source_sha256=hashlib.sha256(b''.join(s.read_bytes() for s in sources)).hexdigest())
    (args.work / 'report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf8')
    print('Composition fixtures:', len(cases), 'failures:', len(failed))
    for row in failed[:5]: print(row)
    if not args.baseline: assert not failed


if __name__ == '__main__':
    main()
