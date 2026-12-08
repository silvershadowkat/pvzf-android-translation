# 4.2 pre11 audit checkpoint

Status: published as [4.2 English / ENAI pre-release 11](https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.2-release-11). Translation review, independent Season 1 integration, Portal QA, signed-public smoke and GitHub asset-digest gates passed.

## Reviewed display changes

- 75 guarded metadata display corrections, 91 exact display mappings, four scoped display patterns, six almanac info fields. Internal lookup strings remain unchanged.
- Covers assembled Gods upgrade sentences, global damage bonuses, speed-to-damage conversion, route headings, Fruit Ninja launch directions, special melon appendices, modifier descriptions, controls, round descriptions and Duos recording instructions.
- Latest Blooms 4.2 pin: e08bcc6f82e89186f29d323509da4f8d47957f06. Compared against 9c563b845773ba4d3c0e4f64ef4fb0a05ab623a7.
- Reviewed 22 changed upstream plant info records by seedType, nine modifier deltas and six menu deltas. Kept newer, source-reviewed Android descriptions where the PC text was incomplete.
- Refreshed plant info IDs 11, 16, 36, 41, 251 and 255. Doom explosion radius remains 3.7 from the Android source. Giant Wall-nut text does not claim instant kills. Existing recipes remain.
- Current source values and canonical translated names take precedence over literal machine wording. No gameplay IDs or plant names were renamed.

## Verification completed

- 7,034 real Java display fixtures; managed refresh checks preserve 11 save/settings/unknown fixtures.
- 154 Python tests. Format placeholders, protected metadata keys and display-pattern scope are guarded.
- Inventoried 236,511 serialized objects and 21,921 components. Strictly decoded 21,132 component trees; raw UTF-8 recovery inspected the remaining 789.
- Tested 3,305 selected display fields and 851 recovered CJK strings. Remaining recovered CJK is in stat notes/internal names. Credits and literal internal command examples also retain Chinese intentionally. Raw recovery is not equivalent to a complete decoded schema.
- Recovered component identities: 573 PlantDataAsset, 186 ZombieDataAsset, 11 ZombieEntity, six BulletEntity, three PlotDataAsset, six built-in unresolved references and four other components.
- Staging compares every serialized object: only resources.assets:4671 (LawnStrings) differs. Six info fields change; all other object payloads match.
- The translation-only candidate preserved native code, DEX, audio and AI assets. Integrated QA APK verification also checks certificate, 16 KB alignment, compression, duplicate entries and every ZIP entry outside the explicit display/launcher changes; original modern game code, audio and AI assets remain identical.
- Portal-only functional checks: Gods setup, Fruit Ninja console, automatic cutting, upgrade pagination/selection/resume, special melon effects, Duos introduction and round-card layout. This is not full stage completion or full compatibility validation.

## Abyss Season 1 design and validation requirements

The 3.0.1 chat and its feasibility report were reviewed. Both releases use Unity 2022.3.62f1c1, but that does not make their compiled methods interchangeable. Old managers and progression types are absent in 4.2; normal stats and multiple attack implementations changed. The earlier comparison found 124 changed comparable plant stat rows.

The independent implementation addresses the following requirements:

1. Separate Season 1 progression/save ownership, including rewards, restart, failure and completion. Neither the modern Abyss key space nor modern save resets may be reused.
2. Frozen old plants/zombies, numeric stats, attack behavior, recipes, unlocks, buffs and stage rules. A numeric stat overlay alone is insufficient.
3. A separate old almanac context for names, descriptions, recipes, search, tooltips and live stats, including browsing outside combat. Do not swap the shared modern dictionaries globally.
4. Ghost plant behavior on stages 17/27. Old isGhost/SetGhostPlant semantics are absent in 4.2. Invincible ordinary Gloom-shrooms are not a verified replacement.
5. Tests entering/leaving the old mode and returning to modern Abyss, Odyssey, ordinary almanac and Parallel Adventure, with save hash/identity checks.
6. Equivalent ARM64 and ARMv7 native builds.

## Spanish reference review

Release: https://github.com/unbane1415/PVZ-Fusion-Android-Espa-ol/releases/tag/pvz4.2_2

APK SHA-256: 7f809da06f01bfc4deeafcfa2e4a0257109ef8d70b5f64f47b8b01d2c81b3a96. Download verified against release digest.

Observed on Portal:

- Classic level selection, difficulty selection, shop and plant upgrade interface are present; level 1 reaches plant selection.
- Opening the almanac from Classic plant selection leads to the regular book. The bottom tip overlaps the search field. The original 3.0.1 book also has Odyssey categories, so category labels alone do not establish a wrong catalog. Frozen recipes/stats need a direct source comparison.
- Native logs report loading a 761-plant catalog. This does not establish a frozen old catalog or old combat parity.
- The APK contains only ARM64 libraries.
- Classic progress uses a separate abyss_classic_progress.json file. The fallback path contains the Spanish package name, which would need to change in a port.
- libabyss_classic.so contains the native implementation, but its C++ source was not found in the public repository. Its source is not required by our independent implementation.

Not yet established: full 30-stage behavior, final settlement, ghost friendly fire, all old attack branches, isolated recipes, complete save boundary behavior. Do not report these as defects without comparative evidence.

The Spanish binary has not been bundled into EN or ENAI. Copying it unchanged would not satisfy the old almanac, ABI and source-verification gates.

## Independent implementation milestone

The implementation hosts the pinned original English 3.0.1 pre4 player in its own Android process. Original IL2CPP, main/Burst libraries and Unity data remain byte-identical. Only four read-only assets/bin/ and four bin/Data strings in each old libunity are namespaced to assets/aby/Data. The patcher rejects writable or executable changes and proves that reversing the substitutions restores the original binary. No Spanish binary is bundled.

The runtime loads native libraries directly from aligned entries in the installed signed APK. A small hash-verified, read-only Java/resource host supplies the old classes and dictionary. Context storage, preferences, databases and native persistentDataPath point to separate Season 1 roots. The main 4.2 process exits before the old runtime opens. Returning restarts the modern process.

Portal evidence: old metadata SHA-256 matches 3d18e791276bfc3f974244b35277ae8376cf01494e82ddcb894ebdb77816acb4; direct Season 1 menu, perks and difficulty selection work; full basic almanac preview leaves the old profile byte-identical. Native preview scopes pass nested/thread/exception tests on ARM64 and ARMv7. A short 8-byte exit method hook was removed before release; larger existing menu handlers handle exit. Corrected startup now routes through normal notice cleanup without observed exceptions.

A fresh old profile exposed only two basic cards. A targeted prerequisite initialization now supplies the original Adventure-45 baseline within the legacy process only. It does not grant Abyss currency, levels, inventory or buffs. Portal confirms the expected basic roster and normal placement/combat after this change.

Both native ABIs compile. Added hook method spans were reviewed in both pinned metadata dumps; remaining hooked methods exceed the trampoline footprint. Actual ARMv7 rendering exposed two inherited Dobby defects: ARM executable allocations could be halfword-aligned, and InterceptEntry::thumb_mode was not initialized for ARM targets. Poisoned constructor storage reproduced a two-byte source shift in relocated instructions. Both defects are fixed in a locally patched copy of the pinned source archive. Controlled native regression tests reject the original defects and pass 100 call-throughs plus hook restoration with the fixes. Full translated EN and ENAI ARMv7 startup, original Season 1 and the fallback legacy classloader now pass on Portal. Dobby symbols remain private to each bridge.

Stage 17 and 27 diagnostics confirm both original seed-1070 ghost placements return non-null at column 5, rows 1 and 4; the stage-17 lawn shows translucent ghosts. Stage-27 setup/exit preserves the old level and money and leaves the modern profile byte-identical. Direct stage-setup return now restarts 4.2 using a clean task. This is not a claim of full stage completion.

## Test-device state

Portal now has signed public pre11 EN and ENAI in ARM64. All three original save files were restored byte-for-byte with original app ownership after the final checks. The disposable boosted Season 1 profiles and old prototype caches were removed. Original stay-awake value 0 is restored. No S26 operations were performed.

## Additional Portal save and recognition evidence

- Actual Season 1 reset changes the disposable old profile from level 27 to level 1 with 2,000 currency; the modern profile is byte-identical.
- A shop purchase deducts 3,000; a basic plant upgrade deducts 50; a perk purchase deducts 50. Owned skin, upgrade level and perk persist across full old-process restart. Modern profile bytes remain unchanged.
- Stage 6 failure and Restart return to the original roster, preserving its level and remaining currency. These checks do not claim a full clear.
- ENAI ARMv7 loads the forced Android 6-7 classloader path, enters the old book and returns to 4.2 without a modern-profile change.
- Offline AI native warmup and real Peashooter fixture inference pass on Portal (plantType 0, similarity 0.79368). Blank drawing rejection is English. Recognition binds only to loopback and the service exits on Season 1 handoff.
- Public build candidates strip native debug symbols while proving loaded ELF sections are identical. Models, original modern IL2CPP, audio and unrelated ZIP entries remain protected by full entry comparisons.

## Known limits

The audit uses pinned source/data comparison plus targeted device tests. It does not claim that every stage has been played, that all Android/GPU combinations have been tested, or that proper-name credits/internal command examples are fully English. The authored stock 4.2 Abyss card was disabled upstream; the public chooser exposes only original Season 1 unless that separate modern path is explicitly enabled after validation. The frozen old runtime adds approximately 570 MB to each download.

## Completion test

An actual original Season 1 stage-1 battle was completed on Portal using a clearly disposable boosted old-profile fixture. The original settlement showed 149 zombies defeated, 100 stage reward, 200 first-clear reward and 120 for four remaining mowers, totaling 420. The old profile advanced from level 1 / 2,000 to level 2 / 2,420 and returned to the stage-2 selector. The modern profile stayed byte-identical. Boosted test data is not part of either public APK and must be removed from Portal. This verifies completion/save routing, not natural difficulty balance.

## Signed public-package gates

Both APKs pass signature, full ZIP-entry comparison, read-only Unity adaptation, native export and 16 KB alignment checks. Source fingerprints match the packaged build. Signed public ARM64 EN/ENAI startup passes; ENAI also passes the fresh Season 1 handoff and real offline Peashooter inference. Both ABIs were exercised in QA. Public diagnostics are disabled. Detailed hashes and evidence are in testing/ANDROID42-PRE11-BUILD.json.

A minor cosmetic issue remains: the long Purgatory title can extend beyond its Recommended Levels card label. This does not affect its translation or gameplay.

## Optional download split

Pre11 now has standard EN/ENAI and optional AbyssS1 EN/ENAI downloads. Standard packaging is the default; --with-season1 explicitly enables the frozen runtime. The standard builds exclude legacy activities, Java classes, native launcher hooks and all 21 legacy payload entries. The original included APKs remain byte-identical under explicit AbyssS1 filenames.

Paired APK comparison proves every modern entry except AndroidManifest.xml, classes2.dex and the two feature-configured translation bridges remains identical. Standard EN is 760,569,828 bytes; standard ENAI is 1,026,192,198 bytes, saving about 580 MB each. Package IDs, certificate and per-edition version codes are unchanged.

Portal confirms standard EN ARM64 startup and menu cleanup, standard ENAI ARMv7/ARM64 startup and real offline inference, untouched old-profile bytes while using Standard, and restored Season1 progression on an in-place switch back. All four original save files and the sleep setting were restored after these checks. See testing/ANDROID42-PRE11-SPLIT.json.
