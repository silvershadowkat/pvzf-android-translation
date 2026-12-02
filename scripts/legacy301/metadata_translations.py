import os
from pathlib import Path
import json,re
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve()
d=json.loads((W/'translations.json').read_text(encoding='utf8'))
# Complete display templates from the 3.0.1 metadata. Numeric substitutions are
# captured only by whole-string rules, never by substring or identifier rewrites.
pairs=r'''
\n价格：|\nPrice:
finalWavePrefab预制体加载错误|Failed to load finalWavePrefab
hugeWavePrefab预制体加载错误|Failed to load hugeWavePrefab
{0}没有对应数据|No data found for {0}
【普通】\n|[Basic]\n
【究极】\n|[Ultimate]\n
【超级】\n|[Super]\n
上一次自动保存第{0}轮|Last autosave: round {0}
不满足自动种植的条件|The requirements for automatic planting are not met
与植物枚举名称不一致|Does not match the plant enum name
产出叶绿素总计：{0}\n|Total Chlorophyll earned: {0}\n
价格：\n{0}叶绿素|Price:\n{0} Chlorophyll
关卡叶绿素产出：{0}\n|Stage Chlorophyll reward: {0}\n
初始阳光+{0}|Starting Sun +{0}
剩余刷新次数：|Rerolls left:
剩余小推车数量：{0}，获得叶绿素：{1}\n|Mowers left: {0}; Chlorophyll earned: {1}\n
卡牌价格降低{0}|Card costs reduced by {0}
卡牌便宜\n{0}阳光\n|Card Discount\n{0} Sun\n
卡牌冷却速度增加{0}%|Card recharge speed +{0}%
卡牌加速\n{0:F0}%，上限150%\n|Card Recharge\n{0:F0}%, cap 150%\n
哔哩哔哩up主-蓝飘飘fly|Bilibili creator: LanPiaoPiaoFly
困难模式产出：{0}\n|Hard Mode reward: {0}\n
场上的射击类植物获得无限射速，但每次攻击都会扣除1%最大生命值（唯一）|Shooting plants on the field gain unlimited attack speed, but each attack costs 1% of their maximum HP (Unique)
尝试地图外面放置僵尸|Attempted to place a zombie outside the map
尝试生成错误的种植预览|Attempted to create an invalid planting preview
开局的第1个植物不消耗阳光（唯一）|The first plant placed costs no Sun (Unique)
当前叶绿素：|Chlorophyll:
当前时间戳：|Current timestamp:
当前植物已满级|This plant is already at maximum level
当前等级：{0}\n\n升级条件：\n通关深渊第{1}关\n\n升级消耗：{2}|Current Level: {0}\n\nRequirement:\nClear Abyss stage {1}\n\nUpgrade Cost: {2}
当前词条数：{0}/{1}|Modifiers: {0}/{1}
手套冷却速度增加{0}%|Glove recharge speed +{0}%
手套冷却速度增加{0}%，锤子的冷却速度增加{1}%|Glove recharge speed +{0}%; Hammer recharge speed +{1}%
手套加速\n{0:F0}%\n|Glove Recharge\n{0:F0}%\n
按Tab切换鼠标位置格子类型\n按住A(D)移动鼠标切换为草地(泥土)\n按C保存，保存的关卡会在自定义关卡生效\n在暂停菜单中点击查看词条中可以自选开启某种词条|Press Tab to change the tile under the cursor.\nHold A (D) and move the cursor to paint grass (dirt).\nPress C to save for use in Custom Levels.\nChoose View Modifiers in the pause menu to enable modifiers.
旅行冒险：第{0}关|Travel Adventure: Stage {0}
无法找到陆地|Land could not be found
暴击率\n{0:F0}%，上限60%\n|Critical Chance\n{0:F0}%, cap 60%\n
未找到与 Head 匹配的段索引。|No segment index matches Head.
未找到描述|Description not found
未找到相关描述！|No description available!
未知植物|Unknown Plant
杀敌数量：{0}\n|Zombies defeated: {0}\n
极限模式产出：{0}\n|Extreme Mode reward: {0}\n
植物上限\n{0}株|Plant Limit\n{0}
植物可种植数量+{0}|Plant limit +{0}
植物可种植数量+{0}，超级植物可用数量+{1}，究极植物可用数量+{2}|Plant limit +{0}; Super Plant limit +{1}; Ultimate Plant limit +{2}
植物子弹的暴击伤害增加{0}%|Plant projectile critical damage +{0}%
植物子弹的暴击率增加{0}%|Plant projectile critical chance +{0}%
植物子弹的暴击率增加{0}%，暴击伤害增加{1}%|Plant projectile critical chance +{0}%; critical damage +{1}%
植物每15秒回复{0}点生命值|Plants recover {0} HP every 15 seconds
植物每损失10%血量增加{0}%伤害减免|Plants gain {0}% damage reduction for each 10% HP lost
植物每损失10%血量增加{0}%攻击力|Plants gain {0}% attack power for each 10% HP lost
植物生命值上限+{0}%|Plant maximum HP +{0}%
植物生命值上限+{0}%，每15秒回复{1}点生命值|Plant maximum HP +{0}%; recover {1} HP every 15 seconds
植物的攻击力增加{0}%|Plant attack power +{0}%
植物的攻击速度增加{0}%|Plant attack speed +{0}%
植物限制：{0}/{1}\n|Plant limit: {0}/{1}\n
每1%暴击率为植物增加3%暴击伤害|Each 1% critical chance grants plants 3% critical damage
每{0}%攻速加成为植物增加{1}%攻击力|Each {0}% attack speed bonus grants plants {1}% attack power
每{0}%暴击伤害为植物增加{1}%攻击力|Each {0}% critical damage grants plants {1}% attack power
每{0}%暴击率加成为植物增加{1}%攻击力|Each {0}% critical chance bonus grants plants {1}% attack power
每{0}点生命恢复为植物增加{1}%攻击力|Each {0} HP recovery grants plants {1}% attack power
每{0}额外初始阳光为卡牌价格降低{1}|Each {0} extra starting Sun reduces card costs by {1}
没有找到fallbackTarget|fallbackTarget was not found
没有找到{0}的轴心，名称为Shadow|Shadow pivot not found for {0}
没有找到卡槽|Card slot not found
没有找到类型|Type not found
没有找到类型为{0}的{1}|No {1} found for type {0}
没有找到类型为{0}的场地物品|No board item found for type {0}
没有找到类型为{0}的子弹，编号为{1}|No projectile found for type {0}, ID {1}
没有找到类型为{0}的植物Prefab|No plant prefab found for type {0}
没有找到类型为{0}的植物Preview|No plant preview found for type {0}
没有找到类型为{0}的物品|No item found for type {0}
深渊：第{0}关|Abyss: Stage {0}
生命恢复\n{0}/15秒\n|HP Recovery\n{0}/15 seconds\n
的预制体| prefab
究极植物\n可用数量\n{0}株\n|Ultimate Plants\nAvailable\n{0}\n
究极植物可用数量+{0}|Ultimate Plant limit +{0}
究极限制：{0}/{1}|Ultimate limit: {0}/{1}
第{0}关\n场景：{1}\n总波数：{2}波\n特殊环境：{3}\n减伤强度：{4}|Stage {0}\nScene: {1}\nWaves: {2}\nSpecial Conditions: {3}\nDamage Reduction: {4}
第{0}已完成|Stage {0} cleared
英雄|Hero
融合版唯一官方：\r\n哔哩哔哩up主-蓝飘飘fly|Official Fusion creator:\r\nBilibili: LanPiaoPiaoFly
血量加成\n{0:F0}%\n|HP Bonus\n{0:F0}%\n
词条刷新次数+2（唯一）|Modifier rerolls +2 (Unique)
词条刷新次数+3，植物的攻击速度增加{0}%（唯一）|Modifier rerolls +3; plant attack speed +{0}% (Unique)
超级植物\n可用数量\n{0}株\n|Super Plants\nAvailable\n{0}\n
超级植物可用数量+{0}|Super Plant limit +{0}
超级限制：{0}/{1}\n|Super limit: {0}/{1}\n
通关用时：{0}分{1}秒\n|Clear time: {0}m {1}s\n
错误：尝试在{0}行放置{1}类型的僵尸|Error: attempted to place zombie type {1} in lane {0}
锤子加速\n{0:F0}%\n|Hammer Recharge\n{0:F0}%\n
锤子的冷却降低{0}%|Hammer cooldown reduced by {0}%
非首胜无额外产出\n|No extra reward for repeat clears\n
额外阳光\n{0}\n|Extra Sun\n{0}\n
首胜产出：{0}\n|First-clear reward: {0}\n
'''
# Keep literal newlines in the pair format escaped until each row is split.
entries={}
for row in pairs.splitlines():
 if '|' in row:
  a,b=row.split('|',1);entries[a.replace('\\n','\n').replace('\\r','\r')]=b.replace('\\n','\n').replace('\\r','\r')
metadata=json.loads((W/'inputs.json').read_text(encoding='utf8'))
for x in metadata:
 if x['text'].startswith('保存关卡完毕！'):entries[x['text']]='Level saved! Play it in Custom Levels, or share the level file with friends.\nFile: Android/data/com.LanPiaoPiao.PlantsVsZombies30/files/CustomBlock.json'
entries['每{0}%暴击率加成为植物增加{1}%攻击力']='Each {0}% critical chance bonus increases plant attack power by {1}%.'
d['exact'].update(entries)
rules=[]
for source,target in entries.items():
 matches=list(re.finditer(r'\{(\d+)(?::[^{}]+)?\}',source))
 if not matches:continue
 # Every display template in this table uses its arguments in ordinal order.
 assert [int(m[1]) for m in matches]==list(range(len(matches))),source
 pos=0;pattern='^'
 general=any(word in source for word in ['没有','错误：','场景：'])
 for m in matches:
  capture=r'([^\r\n]{1,160})' if general else r'([0-9.+-]+)'
  pattern+=re.escape(source[pos:m.start()])+capture;pos=m.end()
 pattern+=re.escape(source[pos:])+'$'
 target=re.sub(r'\{(\d+):[^{}]+\}',r'{\1}',target)
 rules.append([pattern,target])
# Explicit version-matched rules have precedence over broader inherited rules.
d['regex']=rules+d['regex']
(W/'metadata-translations.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf8')
(W/'translations.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
print('Metadata display entries:',len(entries),'whole display templates:',len(rules))
