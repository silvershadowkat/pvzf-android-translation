# 4.2 pre11 audit checkpoint

Status: translation candidate only. No pre11 release has been published. Abyss Season 1 integration is not implemented and is a release gate.

## Reviewed display changes

- 75 guarded metadata display corrections, 91 exact display mappings, four scoped display patterns, six almanac info fields. Internal lookup strings remain unchanged.
- Covers assembled Gods upgrade sentences, global damage bonuses, speed-to-damage conversion, route headings, Fruit Ninja launch directions, special melon appendices, modifier descriptions, controls, round descriptions and Duos recording instructions.
- Latest Blooms 4.2 pin: e08bcc6f82e89186f29d323509da4f8d47957f06. Compared against 9c563b845773ba4d3c0e4f64ef4fb0a05ab623a7.
- Reviewed 22 changed upstream plant info records by seedType, nine modifier deltas and six menu deltas. Kept newer, source-reviewed Android descriptions where the PC text was incomplete.
- Refreshed plant info IDs 11, 16, 36, 41, 251 and 255. Doom explosion radius remains 3.7 from the Android source. Giant Wall-nut text does not claim instant kills. Existing recipes remain.
- Current source values and canonical translated names take precedence over literal machine wording. No gameplay IDs or plant names were renamed.

## Verification completed

- 7,034 real Java display fixtures; managed refresh checks preserve 11 save/settings/unknown fixtures.
- 151 Python tests. Format placeholders, protected metadata keys and display-pattern scope are guarded.
- Inventoried 236,511 serialized objects and 21,921 components. Strictly decoded 21,132 component trees; raw UTF-8 recovery inspected the remaining 789.
- Tested 3,305 selected display fields and 851 recovered CJK strings. Remaining recovered CJK is in stat notes/internal names. Credits and literal internal command examples also retain Chinese intentionally. Raw recovery is not equivalent to a complete decoded schema.
- Recovered component identities: 573 PlantDataAsset, 186 ZombieDataAsset, 11 ZombieEntity, six BulletEntity, three PlotDataAsset, six built-in unresolved references and four other components.
- Staging compares every serialized object: only resources.assets:4671 (LawnStrings) differs. Six info fields change; all other object payloads match.
- Candidate APK verification checks certificate, 16 KB alignment, compression, duplicate entries and every unchanged ZIP entry. Native code, DEX, audio and AI assets match pre10.
- Portal-only functional checks: Gods setup, Fruit Ninja console, automatic cutting, upgrade pagination/selection/resume, special melon effects, Duos introduction and round-card layout. This is not full stage completion or full compatibility validation.

## Abyss Season 1 release gates still open

The 3.0.1 chat and its feasibility report were reviewed. Both releases use Unity 2022.3.62f1c1, but that does not make their compiled methods interchangeable. Old managers and progression types are absent in 4.2; normal stats and multiple attack implementations changed. The earlier comparison found 124 changed comparable plant stat rows.

Required implementation and tests remain:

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
- Opening the almanac from Classic plant selection leads to the regular book with modern Odyssey categories. The bottom tip overlaps the search field. These are concrete areas to help improve.
- Native logs report loading a 761-plant catalog. This does not establish a frozen old catalog or old combat parity.
- The APK contains only ARM64 libraries.
- Classic progress uses a separate abyss_classic_progress.json file. The fallback path contains the Spanish package name, which would need to change in a port.
- libabyss_classic.so contains the native implementation, but its C++ source was not found in the public repository. Source has been requested from the user.

Not yet established: full 30-stage behavior, final settlement, ghost friendly fire, all old attack branches, isolated recipes, complete save boundary behavior. Do not report these as defects without comparative evidence.

The Spanish binary has not been bundled into EN or ENAI. Copying it unchanged would not satisfy the old almanac, ABI and source-verification gates.

## Test-device cleanup

Portal EN and ENAI are restored to their original pre10 APK hashes. All three backed-up accessible save files match their original hashes, package identities and first-install times are preserved, and the original stay-awake value is restored. The temporary Spanish reference app was removed. No S26 operations were performed. ENAI startup was checked; full legacy playtesting remains open.
