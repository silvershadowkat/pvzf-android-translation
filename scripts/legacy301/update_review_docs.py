import os
from pathlib import Path
import json,hashlib
W=Path(os.environ.get('PVZF301_WORK',Path.cwd()/'work/upgrade301')).resolve();R=Path(__file__).resolve().parents[2];audit=R/'docs/testing/3.0.1-pre1'
d=json.loads((W/'translations.json').read_text(encoding='utf8'));c=json.loads((W/'display-census.json').read_text());a=json.loads((W/'final-bundle-audit.json').read_text());c.update(exact_entries=len(d['exact']),whole_display_rules=len(d['regex']),dictionary_bytes=(W/'translations.json').stat().st_size);(audit/'display-census.json').write_text(json.dumps(c,indent=2),encoding='utf8');(audit/'native-api-audit.json').write_bytes((W/'native-api-audit.json').read_bytes())
doc='''# Android 3.0.1 pre-release 1 verification

Final-byte Portal verification and publication are in progress. This work is isolated on `agent/translation-3.0.1-prerelease1`, based on immutable 4.2 pre5. It does not replace the 4.2 branch, releases or download links.

## Version and inputs

- Original Android 3.0.1 SHA256: `346ba354488f0c12dc73b066813b4a237a62c149c7d80de9e1ee7308366ed428`.
- Android 2.8.2 reference SHA256: `035d346b78081bca33b6dd7ac610745fde70e4153d4ee744ec1eae44830ea981`; PC 2.8.1 was also examined. The supplied older Android APK identifies itself as 2.8.2.
- Blooms `3.0.1_android_v2`, commit `dd998bbd5ed82323afdbc2144aeed4d27f3e68d9`.
- Canonical naming base: immutable public 4.2 pre-release 5. No changing files from the concurrent 4.2 chat were used as translation inputs.
- Package: `com.LanPiaoPiao.PlantsVsZombies30`. Original launcher label: `PlantsVsZombiesRH`. Version code: `3010001`.

The user permits best-effort English names and descriptions specifically for this older edition. No AI gameplay edition or private MOD was requested.

## Translation and images

All 464 original plant and 164 original zombie catalog records match the archived Blooms source. Extra mod records are not appended. Canonical names are protected from repeated alias expansion, including the Giga Mecha-nut Zombie name. Missing Ducky Tube descriptions and names were completed.

The actual Java translator passes 6,866 source and runtime-composite occurrences plus 66 regression fixtures, including changing numeric perk values. The audit includes all 162 Chinese enum labels from seven enums. Archived runtime-composed keys are retained even when no complete string appears in metadata. No serialized UI text fields remain Chinese. The 41 internal Skeleton/font resource names and 20 BCL calendar/Unicode literals remain unchanged because they are not display labels or safe asset-renaming targets.

Visible-alpha OCR reviewed 2,274 texture canvases of at least 32 by 16 pixels, followed by manual checks of text-like false positives. Twenty-three additional English texture edits cover old menu variants, seasonal logos, profile signage, credits, vehicle graffiti and the Qing zombie talisman/badge. Pixels outside reviewed atlas/text regions are unchanged before encoding, and original vehicle alpha is retained. Existing English art and the credits parchment are also included. Texture formats remain unchanged; sprite mesh corrections prevent English letters being clipped by old Chinese outlines.

Button captions fit their existing rectangles. Almanac headers use a single line, page hints are shortened, and cost/category captions fit their cards. Dynamic paragraphs are excluded from caption rules and retain their original wrapping and pagination. Both original dynamic source fonts contain every character required by the dictionary.

## Abyss 17 and 27

The original 3.0.1 `CreatePlant.CheckBox` indexes `Board.iceRoads` before that list is initialized during the scripted Ghost Gloom placement. The older 2.8.2 path uses an already-sized array. The resulting `ArgumentOutOfRangeException` interrupts board initialization, causing the missing Ghost Glooms and zombies.

The repair scopes a placement-check bypass to `AbyssManager.GhostPlant`, plant 1070, column 5, rows 1 and `rowNum - 2`, and the same board. The original helper is only called by the affected stages. Normal planting checks and all other free placements pass through. One optimized original call site leaves the unused `this` argument unspecified, so the wrapper deliberately never inspects it. The scoped board pointer is restored on exit and is not retained across scenes.

Portal tests reproduced the original exception, then verified both Ghost Glooms on stages 17 and 27. The production runtime also loads stage 27 without the exception. With no attacking player plants placed, a Wall-nut lost HP from 4,000 to 1,600 and a zombie from 810 to 378, confirming Ghost Gloom damage to both sides. Zombies spawn and waves advance. These are focused regression checks, not a complete playthrough of every stage.

## Integrity and performance

All 157,110 serialized objects were compared with the pinned original. Exactly 1,731 display objects differ: 1,508 text/layout components, 125 TextAssets, 71 textures, 13 sprite meshes and 14 header rectangles. Only reviewed display fields changed. Gameplay object data, internal identifiers, original native libraries and original IL2CPP metadata are unchanged. The gameplay repair is a separate version-specific runtime hook.

The runtime uses two render hooks and two narrowly scoped repair hooks. It adds no per-frame update hook or scene scan. Translations and metadata lookups are cached with bounded retained text and rooted managed strings. Unused newer-edition recipe code was removed. Public packaging rejects diagnostic builds, stale runtime binaries, stale dictionaries and bundles that differ from their object audit. Both ABIs compile, expose all 26 required IL2CPP APIs and use 16 KB bridge ELF alignment.

## Device discipline

All installation and live tests use the AYN Odin 2 Portal, model verified before testing. No Retroid, S26 or AYANEO installation/testing is authorized for this edition. The dedicated package did not exist beforehand. Its fresh initial save is backed up separately, and only disposable package-30 fixtures are used. Other game profiles are untouched. Original Portal power settings must be restored after final verification.
'''
(R/'docs/testing/ANDROID301-PRERELEASE1.md').write_text(doc,encoding='utf8')
p=R/'CLAUDE.md';s=p.read_text(encoding='utf8');at=s.index('# Historical base:');head='''# Active isolated work: Android 3.0.1 pre-release 1

Branch `agent/translation-3.0.1-prerelease1`, based on immutable 4.2 pre5. Do not edit the other chat's 4.2 worktree or move its tags/download links. That chat finished pre6 before Portal testing began here.

The user permits complete best-effort English translation, including invented/contextual names, for this older edition only. Use exact-version Blooms commit `dd998bbd5ed82323afdbc2144aeed4d27f3e68d9` plus the pinned public pre5 naming base. Keep package `com.LanPiaoPiao.PlantsVsZombies30`, original launcher label `PlantsVsZombiesRH`, and `30` APK filenames. No AI gameplay or private MOD edition was requested.

The verified Abyss 17/27 initialization repair is in `runtime301/abyss_ghost_fix.inc`. It only bypasses CheckBox during the stock helper's two scripted Ghost Gloom placements. Never inspect that helper's unused `this`: one LTO call site leaves it unspecified. Normal planting and all other placements pass through. Focused Portal tests verified spawns, zombie/wave progress and damage to plants and zombies.

See `docs/testing/ANDROID301-PRERELEASE1.md` and `docs/testing/3.0.1-pre1/`. The 6,866-occurrence Java census and 66 fixtures pass, with no remaining CJK UI fields. Image review covered 2,274 canvases. The complete object audit permits only 1,731 display-object changes out of 157,110. Original native libraries/metadata and gameplay asset data are unchanged. Keep diagnostic mode OFF for publication and test final APK bytes.

Source tooling is `scripts/legacy301`, using `PVZF301_WORK` for extracted inputs/intermediates. Deliverables are outside Git under the project's releases directory. Do not commit generated dictionaries/almanacs, APKs, dumps, extracted game files, raw source textures or signing material. Reviewed English PNGs and compact audit evidence are tracked.

Device policy: AYN Odin 2 Portal only. SDK ADB server port 5039; resolve the serial from local `work/upgrade301/device-original.json` and verify model `Odin2 Portal`. Never use Retroid, S26 or AYANEO. Never reset a shared ADB server. Package 30 did not preexist. Restore the fresh package-30 save and original Portal power settings (stay-awake 0, timeout 60000) after final testing.

Final audited bundle and production-runtime guards are ready. Final-byte layout/device verification, source review, signing/scan and publication are still pending. Publish 3.0.1 pre-release 1 on its own immutable tag only when those checks pass.

''';p.write_text(head+s[at:],encoding='utf8')
provenance=R/'assets/artwork-3.0.1/provenance.json';v=json.loads(provenance.read_text());v['reviewed/']=dict(tool='Built-in image_gen.imagegen',method='Generated English lettering/icon edits, formatted with System.Drawing. Vehicle edits retain original pixels outside text regions and original alpha.',prompt_file='generation-prompts.json',generation_constraints='Replace specified Chinese lettering with reviewed English; preserve sprite layout, proportions, transparency and unrelated artwork.',english_text=['PLAYER PROFILE','ALMANAC','SHOP','START ADVENTURE','ODYSSEY','ODYSSEY TRIALS','ODYSSEY GAMES','ODYSSEY ADVENTURE','CLASSIC ODYSSEY','PLANTS VS ZOMBIES FUSION','FULL VERSION','Brains, please! / No trouble!','Official PvZ Fusion: / Bilibili creator LanPiaoPiaoFly','ENGLISH EDITION','SEAL','STONE']);provenance.write_text(json.dumps(v,indent=2),encoding='utf8');print('Updated verification notes and artwork provenance')
