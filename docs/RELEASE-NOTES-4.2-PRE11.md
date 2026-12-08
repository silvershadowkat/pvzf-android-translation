# PvZ Fusion 4.2 English / ENAI pre-release 11

Choose one download:

| Download | Approximate size | Abyss Season 1 | Magic Plantbrush |
| --- | ---: | --- | --- |
| [EN Standard](https://github.com/silvershadowkat/pvzf-android-translation/releases/download/v4.2-release-11/PvZ-Fusion-4.2-English-prerelease11-Standard.apk) | 761 MB | No | Official online service |
| [ENAI Standard](https://github.com/silvershadowkat/pvzf-android-translation/releases/download/v4.2-release-11/PvZ-Fusion-4.2-English-prerelease11-AI-Standard.apk) | 1.03 GB | No | Bundled offline plant recognition |
| [EN + Abyss S1](https://github.com/silvershadowkat/pvzf-android-translation/releases/download/v4.2-release-11/PvZ-Fusion-4.2-English-prerelease11-AbyssS1.apk) | 1.34 GB | Included | Official online service |
| [ENAI + Abyss S1](https://github.com/silvershadowkat/pvzf-android-translation/releases/download/v4.2-release-11/PvZ-Fusion-4.2-English-prerelease11-AI-AbyssS1.apk) | 1.61 GB | Included | Bundled offline plant recognition |

Standard is the smaller default choice. Both options for the same edition use the same package/signature and can be installed over each other without uninstalling. Modern and Season 1 progress stay separate; selecting Standard keeps existing Season 1 saves for a later switch back. EN and ENAI remain separate apps with separate saves.

The two original pre11 APKs are unchanged and are now labelled AbyssS1. The new Standard APKs exclude the legacy runtime, activities, native hooks and data, saving about 580 MB each.

- Added original Abyss Season 1 under Challenge > Abyss, with its original 3.0.1 plants, zombies, recipes, shop, upgrades, stage rules and almanac. It runs in a separate process with separate progress. Existing 4.2 saves are not imported into Season 1.
- Fixed mixed Chinese in Gods upgrade cards, global damage bonuses, speed-to-damage effects, route headings, Fruit Ninja directions, special melon descriptions and related dynamic text.
- Reviewed the latest Blooms 4.2 translations and refreshed six plant info records while retaining newer Android mechanics. Canonical plant names and gameplay identifiers remain unchanged.
- Fixed two inherited ARMv7 native-hook defects that could cause startup crashes. Removed unused Java classes from packaging and stripped native debug symbols without changing loaded code.

Choose EN for the official online Magic Plantbrush service. Choose ENAI for the bundled offline plant recognizer. Update the same edition in place to keep its save; EN and ENAI keep separate profiles. Do not uninstall first.

The optional AbyssS1 downloads include the frozen old runtime. Season 1 requires Android 6 or newer; ENAI requires Android 8 or newer. The hidden stock 4.2 Abyss path remains disabled as authored upstream.

Verification includes 154 Python tests, 7,034 display fixtures, both ARM ABIs on the AYN Odin 2 Portal, isolated shop/upgrade/perk persistence, reset, failure/restart, original ghost setup on stages 17/27 and a stage-1 completion/reward test using a disposable boosted QA profile. Offline Peashooter inference also passed. Original Portal saves were restored after testing. This is targeted playtesting and source/data comparison, not a claim that every stage or device has been tested.

Known remaining text is limited to retained creator credits/proper names and internal command examples in the audited fields. A long Purgatory title can overflow its Recommended Levels card label. The audit report records coverage limits.
