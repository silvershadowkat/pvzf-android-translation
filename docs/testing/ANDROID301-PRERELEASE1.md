# Android 3.0.1 pre-release 1 verification

Production APK installation, startup, layout and focused gameplay checks passed on the AYN Odin 2 Portal. This work is isolated on `agent/translation-3.0.1-prerelease1`, based on immutable 4.2 pre5. It does not replace the 4.2 branch, releases or download links.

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

Button captions fit their existing rectangles. Almanac headers use a single line, page hints are shortened, and cost/category captions fit their cards. Dynamic Almanac paragraphs are excluded from caption rules and retain their original wrapping and pagination. The static Mechanics explanation uses its existing text autosizing to show all six explanations above the footer without truncation. Both original dynamic source fonts contain every character required by the dictionary.

## Abyss 17 and 27

The original 3.0.1 `CreatePlant.CheckBox` indexes `Board.iceRoads` before that list is initialized during the scripted Ghost Gloom placement. The older 2.8.2 path uses an already-sized array. The resulting `ArgumentOutOfRangeException` interrupts board initialization, causing the missing Ghost Glooms and zombies.

The repair scopes a placement-check bypass to `AbyssManager.GhostPlant`, plant 1070, column 5, rows 1 and `rowNum - 2`, and the same board. The original helper is only called by the affected stages. Normal planting checks and all other free placements pass through. One optimized original call site leaves the unused `this` argument unspecified, so the wrapper deliberately never inspects it. The scoped board pointer is restored on exit and is not retained across scenes.

Portal tests reproduced the original exception, then verified both Ghost Glooms on stages 17 and 27. The production runtime also loads stage 27 without the exception. With no attacking player plants placed, a Wall-nut lost HP from 4,000 to 1,600 and a zombie from 810 to 378, confirming Ghost Gloom damage to both sides. Zombies spawn and waves advance. These are focused regression checks, not a complete playthrough of every stage.

## Integrity and performance

All 157,110 serialized objects were compared with the pinned original. Exactly 1,731 display objects differ: 1,508 text/layout components, 125 TextAssets, 71 textures, 13 sprite meshes and 14 header rectangles. Only reviewed display fields changed. Gameplay object data, internal identifiers, original native libraries and original IL2CPP metadata are unchanged. The gameplay repair is a separate version-specific runtime hook.

The runtime uses two render hooks and two narrowly scoped repair hooks. It adds no per-frame update hook or scene scan. Translations and metadata lookups are cached with bounded retained text and rooted managed strings. Unused newer-edition recipe code was removed. Public packaging rejects diagnostic builds, stale runtime binaries, stale dictionaries and bundles that differ from their object audit. Both ABIs compile, expose all 26 required IL2CPP APIs and use 16 KB bridge ELF alignment.

## Device discipline

All installation and live tests use the AYN Odin 2 Portal, model verified before testing. No Retroid, S26 or AYANEO installation/testing is authorized for this edition. The dedicated package did not exist beforehand. Its fresh initial save is backed up separately, and only disposable package-30 fixtures are used. Other game profiles are untouched. The initial package-30 save and original Portal power settings were restored after verification. The final build remains installed.

## Release evidence

Final APK SHA256: `79afb481a1b474859483bb72d47bad10c079124dfe90afb42840dfaa9ce47c56`. Signature v1/v2/v3, ZIP integrity, 16 KB bridge alignment and package identity checks passed. The installed APK hash matches. See `3.0.1-pre1/device-verification.json` for the exact gameplay candidate and final layout-only delta. The optional local Defender scan could not run (0x80508023), so no clean antivirus scan is claimed.

Release tag: `v3.0.1-release-1`. No 4.2 tags or download links are moved.
