# PvZ Fusion 4.2 English / ENAI pre-release 11

- Added original Abyss Season 1 under Challenge > Abyss, with its original 3.0.1 plants, zombies, recipes, shop, upgrades, stage rules and almanac. It runs in a separate process with separate progress. Existing 4.2 saves are not imported into Season 1.
- Fixed mixed Chinese in Gods upgrade cards, global damage bonuses, speed-to-damage effects, route headings, Fruit Ninja directions, special melon descriptions and related dynamic text.
- Reviewed the latest Blooms 4.2 translations and refreshed six plant info records while retaining newer Android mechanics. Canonical plant names and gameplay identifiers remain unchanged.
- Fixed two inherited ARMv7 native-hook defects that could cause startup crashes. Removed unused Java classes from packaging and stripped native debug symbols without changing loaded code.

Choose EN for the official online Magic Plantbrush service. Choose ENAI for the bundled offline plant recognizer. Update the same edition in place to keep its save; EN and ENAI keep separate profiles. Do not uninstall first.

Season 1 includes the frozen old runtime, adding about 570 MB. Downloads are approximately 1.34 GB (EN) and 1.61 GB (ENAI). Season 1 requires Android 6 or newer; ENAI requires Android 8 or newer. The hidden stock 4.2 Abyss path remains disabled as authored upstream.

Verification includes 154 Python tests, 7,034 display fixtures, both ARM ABIs on the AYN Odin 2 Portal, isolated shop/upgrade/perk persistence, reset, failure/restart, original ghost setup on stages 17/27 and a stage-1 completion/reward test using a disposable boosted QA profile. Offline Peashooter inference also passed. Original Portal saves were restored after testing. This is targeted playtesting and source/data comparison, not a claim that every stage or device has been tested.

Known remaining text is limited to retained creator credits/proper names and internal command examples in the audited fields. A long Purgatory title can overflow its Recommended Levels card label. The audit report records coverage limits.
