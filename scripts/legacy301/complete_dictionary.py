import os
"""Reviewed 3.0.1-only translations. Never change internal resource identifiers."""
from pathlib import Path
import json,re
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve()
read=lambda p:json.loads(p.read_text(encoding='utf8'))
d=read(W/'translations-base.json');exact=d['exact'];inputs=read(W/'inputs.json')
manual={
'被爆炸樱桃一次炸死10个以上的植物':'Have 10 or more plants destroyed by a single Cherry explosion.',
'植物大战僵尸\n融合版':'Plants vs. Zombies\nFusion',
'梦珞专用':'For MengLuo',
'麦蔻也来啦！':'Michael Is Here Too!',
'查看拼图\n':'View Puzzle\n',
'无视血量！小子！':'HP Means Nothing!',
'朗朗乾坤！':'Under a Clear Sky!',
'好吃到爆':'Explosively Delicious',
'力大砖飞！':'Megaton Blast!',
'基洛夫质检员！':'Kirov Inspector!',
'我从哪里来？':'Where Did I Come From?',
'帧伤！小子！':'Damage Every Frame!',
'十足的火力！':'Full Firepower!',
'设置旗帜数\u200b':'Set Flag Count',
'获得xxx效果：xxxxxxxx':'Effect gained: xxxxxxxx',
'开发人员名单\n程序：蓝飘飘fly\n动画：蓝飘飘fly、蓝蝶\n美术：机鱼吐司、蓝蝶\n视频制作：梦珞':'Development Team\nProgramming: LanPiaoPiaoFly\nAnimation: LanPiaoPiaoFly, LanDie\nArt: Gfishtus, LanDie\nVideo: MengLuo',
'制作组名单：\n制作人：蓝飘飘fly\n策划：蓝飘飘fly、机鱼\n程序：蓝飘飘fly\n动画：蓝飘飘fly、蓝蝶\n美术：机鱼、蓝蝶\n视频制作：梦珞\n\n感谢以下朋友们的帮助：（按字母顺序排序）\n北窗遥望、略nd、MC-大麦、潜艇伟伟迷、熔萤、射命丸文、使徒、Tip杨山木雁、小黄鸡、云耀yoke、庄不纯':'Development Team\nProducer: LanPiaoPiaoFly\nDesign: LanPiaoPiaoFly, Gfish\nProgramming: LanPiaoPiaoFly\nAnimation: LanPiaoPiaoFly, LanDie\nArt: Gfish, LanDie\nVideo: MengLuo\n\nSpecial thanks (alphabetical order):\nBei Chuang Yao Wang, Lue nd, MC-Da Mai, Qian Ting Wei Wei Mi, Rong Ying, She Ming Wan Wen, Shi Tu, Tip Yang Shan Mu Yan, Xiao Huang Ji, Yun Yao yoke, Zhuang Bu Chun',
'全新模式：深渊挑战已开放，目前为测试版本S1赛季\n词条获取：每关开始前玩家可以自选若干词条，重复获得已有词条时效果将叠加，每通过5关加3个词条上限\n刷新规则：每次通关获得1次刷新机会，通关已经完成关卡也可以获得\n补充：随着关卡推进，会解锁更强大的词条，如超级之力：超级植物数量+5，在通关第五关后就有机会抽到\n深渊每过2~3个大版本更新重置':'New mode: Abyss Challenge is open for the S1 test season.\nModifiers: Choose modifiers before each stage. Repeated modifiers stack. Every 5 stages cleared adds 3 modifier slots.\nRerolls: Earn 1 reroll per clear, including replayed stages.\nProgress unlocks stronger modifiers. After stage 5, Super Power (+5 Super Plants) can appear.\nAbyss progress resets every 2-3 major updates.',
'自定义关卡使用条款，开发者在此声明：\n自定义关卡为玩家自行制作，如地图存在违反法律法规，侵犯他人权益的行为，请立即退出关卡并删除关卡。游玩关卡视为玩家同意自行承担使用自定义关卡带来的风险和责任。\n点击接受视为接受条款。\n条款最终解释权归开发者所有':'Custom Level Terms\nCustom levels are made by players. If a level violates laws or the rights of others, exit and delete it immediately. By playing a custom level, you accept the risks and responsibility associated with using it.\nSelect Accept to agree.\nThe developer reserves the right to interpret these terms.',
'地图编辑器使用条款，开发者在此声明：\n编辑器仅供正常制作关卡使用。严禁任何违反法律法规，侵犯他人权益的行为。玩家同意自行承担使用编辑器带来的风险和责任。\n点击接受视为接受条款。\n条款最终解释权归开发者所有':'Level Editor Terms\nUse this editor only to create legitimate levels. Content that violates laws or the rights of others is prohibited. You accept the risks and responsibility associated with using the editor.\nSelect Accept to agree.\nThe developer reserves the right to interpret these terms.',
'第1关\n场景：白天\n总波数：40波\n允许使用植物等级：2级\n特殊环境：无':'Level 1\nScene: Day\nWaves: 40\nPlant Level Limit: 2\nSpecial Conditions: None',
'抽取次数：\n40/90\n当前up：\n究极忧郁菇\n刷新倒计时：\n100':'Draw Count:\n40/90\nFeatured Plant:\nShroomageddon\nRefresh Countdown:\n100',
'快捷键一览：\n1：铲子\tQ：植物显血\n2：手套\tW：僵尸显血\n3：时停\tE：咖啡豆\n4：锤子\tP：切换飞艇音效\n\t\tV：切换僵尸手套':'Hotkeys:\n1: Shovel\tQ: Plant HP\n2: Glove\tW: Zombie HP\n3: Pause Time\tE: Coffee Bean\n4: Hammer\tP: Airship Sound\n\t\tV: Zombie Glove',
}
tips={
2476:'Fusion Gargantuars have a long reach and can smash plants before they activate.\nTip: Golden Cob\'s special deals 1800 damage, making the Gargantuar in lane 1 throw its Imp quickly.\nAfter it throws its Imp, use Golden Garlic to move it to the next lane and smash the brain.\nSuper Umbrellas can bounce Gargantuars, and crouching Ice Scaredy-shrooms can freeze Balloons.\nBy Ai Ke Mao Bo He. Best: 225',
2485:'Bowling plants release Ice and Fire Balls on death. These can roll downhill.\nDestroy the bowling plants and use their balls to break through a lane!\nTip: Doom Fume-shroom can trigger them. Place it where it can destroy the bowling plants.\nBy Ai Ke Mao Bo He. Best: 400',
2489:'Use the fusion effects created when the cannon fuses plants.\nTip: Fusing Threepeater with Jalapeno can make Gargantuars throw their Imps. Potato Jalapeno can work well with Obsidian Tall-nut.\nDo not shoot Sunflowers: it wastes Sun!\nBy Ai Ke Mao Bo He. Best: 225',
2493:'Each zombie only needs to be used once.\nTip: Football Zombies and regular Zombies are for finishing off brains.\nTry the other zombies one lane at a time.\nBy Ai Ke Mao Bo He. Best: 0',
2496:'Each zombie only needs to be used once or twice.\nTip: Steal Magnet-shroom when it has served its purpose. Trapping a Digger is optional, but helps achieve the best score.\nThere is enough Sun for one extra Bungee, so you may use it three times.\nBy Ai Ke Mao Bo He. Best: 400',
2497:'Welcome to I, Zombie! Use the recommended difficulty. Other difficulties may make a puzzle impossible or allow shortcuts.\nThis is a very easy puzzle. The maps are ordered by difficulty.\nUse Zomboni\'s resistance to ice and Pole Vaulter\'s ability to jump.\nBy Ai Ke Mao Bo He. Best: 350',
2501:'Challenging level: proceed with care.\n\nMagnet Blover can attract Digger pickaxes. Use it to make Diggers surface in the right place.\nTip: Lane 5\'s Twin Sunflower is the main obstacle. Place an Iron Balloon there and bring it down at the right spot.\nFertilizing Blover Pumpkin at the right time produces two Blovers in a row. Fuse a Super Pumpkin in lane 3 to knock down the Iron Balloon.\nBy Qian Zai Bu Guo Yi Meng. Best: 100',
2505:'Moving faster is not always better. Make good use of freezing and slowing.\nBy Shu Zhuang Shang De Huo Yan',
2517:'Find a way to make the zombies crash and eat the brains!\nTip: You only need to use the Frost Trident once.\nPlay on N0. N4 and N5 may not be solvable.\nBy Ai Ke Mao Bo He. Best: 225',
2522:'Ice Tall-nut resists cold. Cherry-nut takes reduced Cherry damage.\nChoose your zombies carefully. This puzzle is solvable on N4, but not on N0.\nTip: A Pogo Zombie and a Coin Umbrella can outmaneuver Squash. Time it while Squash is airborne.\nBy Cuo Luan_Ling Zhi. Best: 200',
2528:'Make good use of Zomboni and Bobsled mechanics.\nZomboni survives one spike hit and moves quickly. Bobsled survives multiple spike hits and is tougher, but slower.\nBy Shu Zhuang Shang De Huo Yan. Best: 425',
2529:'Try using Squash Pogo\'s long jump to get over the plants!\nTip: Use the Umbrella carefully.\nThe rest comes down to the basics.\nBy Ai Ke Mao Bo He. Best: 0',
2530:'Try using Golden and Silver Umbrella Garlic to outwit the Cat Squash!\nTip: It does not check behind itself. Copy Magnet-shroom with Imitater, and watch the Umbrella positions linked by the Golden Pot.\nYou do not need a Digger in lane 2: use Golden Garlic.\nBy Ai Ke Mao Bo He. Best: 125',
2541:'Watch out for Sniper Pea! Could copying a plant on the field with Imitater remove the threat quickly?\nTip: Cherry Catapult projectiles bypass Umbrellas to hit plants in the back. Once out of ammunition, the Catapult advances and crushes plants.\nBy Yu Shan Ya. Best: 200',
2546:'Jack-in-the-Box explosions deal 1,000,000 damage. Use them to remove troublesome plants!\nTip: Place the Snow Shield near the left edge. Silence lets Bungees steal some plants that they normally cannot.\nUse Jack-in-the-Box early; you do not need it later.\nBy Ai Ke Mao Bo He. Best: 125',
2550:'Use cards and Fertilizer to fuse plants!\nCob Cannon can destroy ladders in its blast radius. Careful timing and aim let you remove a ladder without hurting its Ladder Zombie.\nFind a way to eat the Twin Sunflower inside the Scaredy-shroom Pumpkin in lane 2.\nBy Xiao Dong Wan De Hao. Best: 300',
2552:'Find a way for Pole Vaulters to eat Gloom-shrooms. Coordinate your zombies to frighten Scaredy-shrooms.\nTip: In lane 1, trigger the Potato Mine, then send a Pole Vaulter; or use Ice Hypno-shroom to freeze and slow a regular Zombie while the Pole Vaulter eats Gloom-shroom.\nThe zombie eating the Golden Sunflower in lane 4 must be defeated.\nBy Cuo Luan_Ling Zhi. Best: 50',
2555:'Warning: a bug where submarines crush Sunflowers without dropping Sun may make this level impossible. Skip it if this happens. If your version does not have the bug, you can play normally.\n\nWait for the meteor\'s second fall to find something that saves Sun!\nUse normal speed: at higher speeds, Dolphins may miss the brain.\nBy Feng Tian Yu. Best: 450',
2558:'There are traitors everywhere!\nTip: Could a plant destroy the Cherry shell?\nIn lane 1, fuse after using the Digger.\nBy Ai Ke Mao Bo He. Best: 325',
2566:'Try combining Digger Zombies with Yeti to clear this puzzle!\nTip: Use the pickaxe\'s special properties to carve a path.\nThe pickaxe\'s level does not affect whether you can clear the level.\nBy Ai Ke Mao Bo He. Best: 250',
2569:'Use Pole Vaulters\' resistance to being eaten, Golden Garlic\'s lane changes, and Passion Fruit\'s inability to target low zombies.\nTip: Try placing a Pole Vaulter near the right side of lane 5. In lane 2, Doom Hypno Zombie\'s self-destruction may deal with otherwise unkillable spikes.\nIn lane 4, a well-timed Pole Vaulter can protect a Zomboni from being eaten and jump over the Cherry Repeater.\nBy Hong Shao Dai Yu. Best: 125',
2579:'Use Umbrellas and Magnet-shrooms to bring Pogo Zombies down!\nTip: Golden Garlic can help a zombie blow up Gloom-shroom and eat two brains. Use the Garlic after the zombie eats the first brain.\nBy Yong Diao Gou Diao Diao Gou. Best: 125',
2580:'Deal with lane 1\'s Sniper Pea first if possible. Can you reduce its damage beforehand?\nIron Pea Zombie projectiles ignore low plants and work well against distant or protected targets.\nFuse Potato Mine into lane 4\'s Obsidian Tall-nut. Use the cannon and Cherry Potato Mine to pass the potatoes along.\nBy Cuo Luan_Ling Zhi. Best: 250',
2582:'Challenging level: you may skip it after several unsuccessful attempts.\n\nSeveral mechanics interact here:\nLane 1: wait for the Digger to pass Magnet Pumpkin before fusing Mine Pumpkin, so it avoids eating Cactus Pumpkin.\nLane 4: time the cannon shot to destroy the ladder without hurting the Ladder Zombie.\nUse each zombie\'s abilities creatively!\nBy Hong Shao Dai Yu. Best: 50',
2587:'Passion Fruit\'s shrinking special can be very useful.\nIt shortens Pole Vaulter\'s jump, letting it eat or trigger plants it normally misses, including plants behind it.\nTip: Trigger lane 1\'s troublesome Fire Lotus with a Catapult in lane 4.\nBy Ai Ke Mao Bo He. Best: 300',
2599:'Do not underestimate these 10 tiles: there are at least seven solutions!\nTip: Frozen Pear\'s Cherry explosion can bring down Balloons and remove ladders. Could the zombies in lane 4 frighten Cherry Scaredy-shroom?\nLane 1 looks like a time bomb.\nBy Ai Ke Mao Bo He. Best: 75',
2601:'Art is an explosion!\nTip: An overheated zombie explodes on death and can bring down Balloons. Fire fusions apply overheat.\nBlowing up Sunflowers does not help.\nBy Ai Ke Mao Bo He. Best: 125',
2604:'Yeti\'s silence disables plants\' active abilities. Try freezing those plants!\nTip: Frozen spikes do not damage vehicles; frozen Cactus Umbrellas do not stop Balloons; frozen Magnet-shrooms do not stop Diggers.\nWhat happens if you use Doom Fume-shroom to defeat Yeti and restore Magnet-shroom when a Digger reaches the right spot?\nBy Ai Ke Mao Bo He. Best: 225',
}
for x in inputs:
 s=x['text']
 if s.startswith('获得xxx效果：') and s not in manual:manual[s]='Effect gained: sample description.'
 if x['kind']=='TextAsset' and x['id'] in tips and x.get('path')==['tips']:manual[s]=tips[x['id']]
z=read(W/'ZombieStrings-english.json')
sources=read(W/'301/textassets/ZombieStrings.txt')
missing={
(11,'name'):'Ducky Tube Zombie',
(12,'name'):'Conehead Ducky Tube Zombie',
(13,'name'):'Buckethead Ducky Tube Zombie',
(11,'introduce'):'<color=#3D1400>Only certain zombies qualify to wear a Ducky Tube. Some tubes leak, and the zombies cannot fix them. Once they sink, their hunger for brains is gone for good.</color>',
(11,'info'):'A zombie wearing a Ducky Tube.\n\n<color=#3D1400>Toughness: </color><color=red>270</color>',
(12,'introduce'):'<color=#3D1400>People say poor students carry too much stationery. Conehead Ducky Tube Zombie disagrees, mostly because he refuses to admit he is a poor student.</color>',
(12,'info'):'A Conehead Zombie wearing a Ducky Tube.\n\n<color=#3D1400>Toughness: </color><color=red>270+370 (Type I)</color>',
(13,'introduce'):'<color=#3D1400>Buckethead Ducky Tube Zombie did not want a leaky tube, but his rust-prone bucket left him little choice.</color>',
(13,'info'):'A Buckethead Zombie wearing a Ducky Tube.\n\n<color=#3D1400>Toughness: </color><color=red>270+1100 (Type I)</color>',
}
for row,source in zip(z['zombies'],sources['zombies']):
 for key,value in source.items():
  if not isinstance(value,str) or not re.search('[\u3400-\u9fff]',value):continue
  target=missing.get((row['theZombieType'],key))
  if not target and '银质的僵尸雕像' in value:target='A silver zombie statue.\n\n<color=#3D1400>Toughness: </color><color=red>300</color>\n<color=#3D1400>Special: </color><color=red>Unaffected by damage sharing and Umbrella special knockback. After 15 seconds, counts as below the critical HP threshold. Drops 1000 Coins on death.</color>'
  if not target and '金质的僵尸雕像' in value:target='A golden zombie statue, a symbol of wealth!\n\n<color=#3D1400>Toughness: </color><color=red>300</color>\n<color=#3D1400>Special: </color><color=red>Unaffected by damage sharing and Umbrella special knockback. After 15 seconds, counts as below the critical HP threshold. Drops 3000 Coins on death.</color>'
  if not target and '测试伤害的木桩' in value:target='A training dummy for testing damage.\n\n<color=#3D1400>Toughness: </color><color=red>10000</color>\n<color=#3D1400>Special: </color><color=red>Displays the last damage received and average damage per second.</color>'
  if target:row[key]=target;manual[source[key]]=target
(W/'ZombieStrings-english.json').write_text(json.dumps(z,ensure_ascii=False,indent=2),encoding='utf8')
assert all(not re.search('[\u3400-\u9fff]',v) for v in manual.values())
exact.update(manual)
(W/'manual-translations.json').write_text(json.dumps(manual,ensure_ascii=False,indent=2),encoding='utf8')
(W/'translations.json').write_text(json.dumps(d,ensure_ascii=False,separators=(',',':')),encoding='utf8')
print('Reviewed overrides:',len(manual))
