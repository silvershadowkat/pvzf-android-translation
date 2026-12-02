# 4.2 Odyssey plant and modifier rework review

Unreleased source/data update, reviewed December 2, 2026. Verification APKs were built and temporarily tested on Portal; its original APKs and accessible files were restored. This does not publish a release. The current public release remains pre-release 6.

## Source and coverage

Blooms 4.2 was fetched and rechecked at commit `9c563b845773ba4d3c0e4f64ef4fb0a05ab623a7`. This commit updates eight source dumps, including the plant and modifier records, without changing the English translation files. All 762 plant info fields in that dump match the original Android 4.2 catalog exactly. The original APK and both pre6 edition hashes are pinned in the review asset.

The semantic review covers 111 Odyssey forms, including subspecies, promoted forms and the summoned Laser Drone. It reads their records individually by stable plant ID, rather than playing stages or inferring balance changes from names. The modifier census covers all 525 current advanced/ultimate modifiers, zombie modifiers, unlock records and investment records. Each modifier matches one original Android metadata literal by its complete source text after rich-text normalization. Metadata staging also checks the exact original source and exact pre6 value at that literal slot.

The 762-record plant ledger is a source census. It does not claim a new semantic translation audit of the 651 ordinary/non-Odyssey forms outside this review. The earlier pre6 native-path audit remains separate and is not replaced by this catalog review.

## Corrections

- Updated 105 plant description fields, including 83 mechanics descriptions retranslated from current source and related heading/name corrections. Existing plant names and IDs remain unchanged.
- Updated 110 recipe captions from the current source recipes and established catalog ingredient names. This also repairs captions that disagreed with the same plant's ability description, such as Gatling Icicle-shroom's ingredient quantities.
- Corrected 89 modifier/investment descriptions. All 42 investment records were reviewed, including stale bonuses of 20% instead of 30%, 3%/6% instead of 2%/3%, 10% instead of 20%, and 40% instead of 120%. Strict threshold conditions, random giftbox type and unspecified bounty amounts were also corrected to follow the source.
- Added 92 complete-record title aliases. The reported Obsidian Formation, Solar Blast tiers, Cherry Skystrike, Tidal Force, Violent Retaliation, Supermassive Body and Ember Spirit labels are covered. Cherry Skystrike is the plant attack-power modifier; Megaton Blast is the separate plant-side explosive Cherry modifier. They no longer inherit the same old label/effect.

Reworks include base/subspecies and SP firing cycles, magnetic links and metal production, Doom effects, armor interactions, black-hole absorption and duration, charge/energy thresholds, regeneration, summons, freezing, growth, and linked synergies. Descriptions retain current-source conditions, caps and intervals; obsolete prose and unsupported numeric claims are removed. Full before/source/after records are in `assets/odyssey-4.2-rework-review.json`.

## Verification and efficiency

125 Python tests, 4,707 actual Java display regressions and eight managed refresh checks pass. The display suite retains the previous 3,274-case baseline and applies explicit current-source replacements where descriptions changed. The compiled C++ resolver checks all 1,677 title aliases, ordering, tier separation, unknown-record rejection, separator rules and Almanac-only scope.

Both editions were staged independently from their matching pinned pre6 APK. Each compares all 236,511 Unity objects; only LawnStrings (resources.assets, path ID 4671) changes. Within that catalog, restoring the reviewed info/cost fields reconstructs every original record, proving that names, IDs and all other fields are preserved. Every other metadata literal value and protected parser slot remains intact. Metadata-tail compaction retains the established safeguards. The final EN/ENAI dictionary, metadata and catalog hashes match. Source guards reject shifted modifier sources, changed plant text and duplicate plant IDs.

No new hook, pointer lookup, polling loop or per-frame work is introduced. The native change is a bounded, sorted title table using the existing resolver. New dictionary aliases use complete Chinese display records. English-only text retains the existing early return; unused English-only aliases were not added. Staging avoids repeated catalog parsing and bundle decompression.

## Release status and remaining validation

Both EN and ENAI verification APKs were rebuilt and signed with the existing release certificate. The updated native table compiles for arm64-v8a and armeabi-v7a. ZIP alignment, unique entries, certificate continuity and managed-file manifests pass. Exactly eight non-signature entries change from each matching pre6 APK; every other entry is byte-identical, including gameplay libraries, DEX, audio, models, images and fonts.

Signed APK refresh tests pass for both editions: four metadata repairs and twelve Almanac repairs per edition, including repeated old-backup restoration, multiple profiles, both storage roots and preservation of save fixtures.

Both verification APKs installed successfully on AYN Odin 2 Portal. Startup graphics were normal. EN panels checked visually include Cherry Skystrike, Tidal Force, Obsidian Formation, Ember Spirit (including its scrollable final sentence), and plant descriptions/recipe text. ENAI startup and Cherry Skystrike were also checked. Captured app-specific logs contained no FATAL EXCEPTION, fatal signal, JNI-detected error or NullReferenceException. This is representative UI verification, not a screenshot audit of all 111 forms or combat playthrough.

The original pre6 APK hashes, accessible save-file sets and hashes, install identities and stay-awake setting were restored and verified. S26 was not operated. No release was published and no immutable tag was changed. Verification APKs retain the pre6 version codes solely for reversible testing; they are not numbered release artifacts.

Current-source descriptions are the authority for this text review; this is not a combat simulation proving every underlying balance value. Existing image lettering, creator credits, literal commands and unrelated known limitations remain as documented in earlier audits.

Machine-readable staging hashes and scope: [review verification](ANDROID42-ODYSSEY-REWORK-REVIEW.json).
