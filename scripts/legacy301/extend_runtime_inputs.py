import os
"""Cover enum ToString labels and archived runtime-composed displays."""
from pathlib import Path
import json,re
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();H=W/'blooms301/PvZ_Fusion_Translator';read=lambda p:json.loads(p.read_text(encoding='utf-8-sig'))
p=W/'inputs.json';original=W/'inputs-original.json'
if not original.exists():original.write_bytes(p.read_bytes())
inputs=read(original);d=read(W/'translations.json');base=read(W/'translations-base.json')['exact'];old=read(H/'Localization/English/Strings/translation_strings.json')
manual={
'致命暴击':'Deadly Criticals','极速连射':'Rapid Fire','狂战士I':'Berserker I','狂战士II':'Berserker II','整装待发':'Battle Ready','再生之力':'Regeneration','超级之力':'Super Power','究极之力':'Ultimate Power','生命宝石':'Life Gem','速度宝石':'Speed Gem','力量宝石I':'Power Gem I','力量宝石II':'Power Gem II','力量宝石III':'Power Gem III','零元购':'Free Shopping','锤锤乐':'Hammer Time','无限火力':'Unlimited Firepower','残暴之力':'Brutal Power','高级投资':'Advanced Investment','阳光宝石':'Sun Gem','高级密植':'Advanced Planting','高级战备':'Advanced Readiness',
'有丝分裂':'Mitosis','东风快递':'Express Delivery','天降甘露':'Rain of Dew','西夷贡品':'Exotic Tribute','御剑飞行':'Sword Flight','一刀两断':'Clean Cut','回光返照':'Second Wind','僵尸盛宴':'Zombie Feast','怒火攻心':'Furious Heart','金瓜蛋子':'Golden Melons','防爆墙':'Blast Wall','火神之力':"Fire God's Power",'火神专精':'Fire God Mastery','冰神之力':"Ice God's Power",'当头一棒':'Stunning Blow','铁头娃':'Iron Head','催眠曲':'Lullaby','魅惑神力':'Hypnotic Power','大局逆转':'Turn the Tide',
'打折券':'Discount Coupon','致命一击':'Deadly Strike','特制弹药':'Special Ammunition','一针见血':'Pinpoint Strike','真樱':'True Cherry','人多势众':'Strength in Numbers','我是传奇':'I Am Legend','好运连连':'Lucky Streak','过载':'Overcharge','星神合一':'Astral Unity',
'Curse_巨人杀手':'Curse: Giant Slayer','Curse_诅咒之力':'Curse: Cursed Power','Curse_诸神黄昏':'Curse: Ragnarok','Curse_荆狂诅咒':'Curse: Thorn Frenzy','Curse_贪婪诅咒':'Curse: Greed','Rogue_后备能源':'Reserve Energy','Rogue_推车保护':'Mower Protection','星月护符':'Star and Moon Charm',
'究极马超':'Giga Football Striker','究极鱼丸':'Pozeidon','究极将军':'Giga Football Striker','究极裂空':'Skystrider Mecha','究极白车':'Jackson Worldwide','究极读报':'Professor Cherryz','究极丑皇':'Queen Jill-in-the-Box','阿尔法领袖':'Ice-borg Executrix Mk. Alpha','黑橄榄骑兵统帅':'Archduke Deathrider',
}
enumrows=[];owner=None
for line in (W/'301/types/dump.cs').read_text(encoding='utf8').splitlines():
 declaration=re.match(r'(?:public|private|protected|internal).*?\b(class|struct|interface|enum)\s+(\S+)',line)
 if declaration:owner=declaration[2] if declaration[1]=='enum' else None
 field=re.match(r'\s*public const \S+ (\S+) = (-?\d+);',line)
 if owner and field and re.search('[\u3400-\u9fff]',field[1]):enumrows.append(dict(enum=owner,name=field[1],value=int(field[2])))
assert len(enumrows)==162,'Unexpected 3.0.1 enum schema'
(W/'enum-display-candidates.json').write_text(json.dumps(enumrows,ensure_ascii=False,indent=2),encoding='utf8')
headings=set();plants=read(W/'301/textassets/LawnStrings.txt')['plants'];english=read(W/'LawnStrings-english.json')['plants'];plantnames={a['name']:b['name'] for a,b in zip(plants,english)}
for row in enumrows:
 source=row['name'];target=d['exact'].get(source) or base.get(source) or manual.get(source)
 if not target and source.startswith('Rogue_'):
  name=source[6:];m=re.fullmatch(r'(.+)专精(I{1,2})',name)
  if m:
   plant=plantnames.get(m[1]) or base.get(m[1])
   if not plant and m[1]=='究极窝炬':plant='Infernal Squashwood'
   if plant:target=plant+' Mastery '+m[2]
 assert target and not re.search('[\u3400-\u9fff]',target),row
 d['exact'][source]=target;headings.add(source)
 if source.startswith(('Curse_','Rogue_')):
  suffix=source.split('_',1)[1]
  if suffix not in d['exact']:d['exact'][suffix]=target
  headings.add(suffix)
 inputs.append(dict(kind='EnumDisplayCandidate',enum=row['enum'],text=source))
# Old exact keys frequently encode a heading + formatted description assembled
# at runtime. They are not redundant just because no literal contains the pair.
retained=0
for source,target in old.items():
 if not isinstance(target,str) or not target.strip() or re.search('[\u3400-\u9fff]',target) or not re.search('[\u3400-\u9fff]',source):continue
 if source not in d['exact']:
  d['exact'][source]=re.sub(r'</?size(?:=[^<>]*)?>','',base.get(source,target),flags=re.I);retained+=1
 inputs.append(dict(kind='ArchivedComposite',text=source))
d['heading_names']=sorted(headings)
# Actual live cards from Portal, including a non-default stacked value.
for source in ['力量宝石I：每10%暴击率加成为植物增加45%攻击力\n价格：300','狂战士II：植物每损失10%血量增加6%伤害减免\n价格：900','再生之力：植物每15秒回复300点生命值\n价格：100','力量宝石I：每10%暴击率加成为植物增加90%攻击力\n价格：300']:
 inputs.append(dict(kind='LiveComposite',text=source))
(W/'enum-display-review.json').write_text(json.dumps({x['name']:d['exact'][x['name']] for x in enumrows},ensure_ascii=False,indent=2),encoding='utf8')
p.write_text(json.dumps(inputs,ensure_ascii=False,indent=2),encoding='utf8');(W/'translations.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8');print('Enum labels:',len(enumrows),'archived mappings restored:',retained,'census inputs:',len(inputs))
