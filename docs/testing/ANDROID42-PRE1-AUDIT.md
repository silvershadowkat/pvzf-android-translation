# Android 4.2 English pre-release 1 audit

## Inputs and scope

Android source: `pvzrh4.2.apk`, SHA256 `cb7e35e60fe3261a7b5dac1b9d9d45db2745098f0bc396b71664f5a9ab8f65db`.

PC 4.2 reference: SHA256 `aa2d372463bc317ae49b38cbb34fafc5d45bd322aea14d0fd4a33d48bda0d6f9`. Blooms translations are pinned to `9beca3383aa8a2b0c5b22a2dd20d8d7c3f54d0b9`; the available translation branch was 4.1. New 4.2 text therefore receives additional translations rather than being presented as an upstream 4.2 English catalog.

Only EN is released here. Existing release tags and earlier APKs are unchanged.

## Migration safeguards

- Metadata is rebuilt from the original 4.2 image by source text, not by 4.1 literal positions. There are 806 added and 155 removed distinct literals. The initial pass translates 3438 literals; all 32 protected parser/identifier slots pass verification.
- Almanac records use stable plant/zombie IDs. Gods entries are reconciled by their IDs and exact source text. Formatting-only reuse requires equivalent source prose. Changed mechanics retain their 4.2 source rather than receiving an old description wholesale.
- The final review applies 918 pending display occurrences, including manually translated unresolved fragments and the 20 new plant and four new zombie entries. Protected drafts retain entity names, numerical tokens and markup; provenance remains in the review asset.
- The final review compares 236511 serialized objects. Only 75 reviewed JSON TextAssets and two Modifier Almanac typography components change in that pass. Both typography objects pass byte-identical unedited serialization before changing the guarded display fields. Font references resolve against current 4.2 objects.
- Earlier stages separately validate font dependencies, product identity, artwork transfer only where original pixels still match, and 17 additional Blooms music clips. Original 4.2 AudioClips and their payloads remain unchanged, including the new boss soundtrack.
- Every original game native library remains byte-identical in the final APK. Shell identity changes and the additional English bridge are audited separately. The package and signing certificate continue the existing EN edition.

## Modifier and vehicle corrections

The shared string helper is `Core.Lawnf`, not the unrelated global `Lawnf` class. The bridge binds `Before(string,string)` explicitly, avoiding its same-arity `char` overload. Title lookup is restricted to the Modifier Almanac card initialization/click scope and primarily uses complete records. The generated table has 1585 aliases, including distinct Vanguard tiers and the guarded Obsidian Formation fallback. A separate bounded list accepts only approved, distinct Ascend headings after the original split; unknown headings remain unchanged. No title-only replacement is used to guess an ambiguous tier.

151 complete modifier metadata records receive source-guarded display corrections after the initial migration. Review covered 107 numerical differences, including equivalent arithmetic and stale PC descriptions. Luck is -27 to +23, Focused Fire halves the headshot requirement, Target Lock doubles ice streams, and Counterstrike triggers once per 0.02 seconds. Notifications such as the Luck format message remain distinct. All other candidate literal bytes and the 32 protected slots are preserved.

The 4.2 heading size and description font differ from 4.1. Two guarded typography edits restore a fitting heading and the established English description face. Back buttons named `Goback` render Close without changing the shared Disabled wording used by settings.

Disassembly shows that 4.2's grounded-driver method now supplies zero vertical velocity instead of dividing height error by the fixed timestep. The older vertical correction is disabled for this build. Existing sprite handling retains its schema and pointer guards. This is not an exhaustive vehicle stress test.

## Verification

- 105 Python regression checks.
- 552 inherited Java display fixtures (seven full-source expectations updated from the explicit 4.2 review), translation behavior checks and eight managed refresh checks.
- 1585 native title aliases, scope/separator rejection, unknown-input handling and Vanguard distinctions.
- 16 restoration checks using the actual signed 4.1 pre10 and 4.2 APKs, preserving save fixtures.
- 8766 display occurrences through the actual Java translator: 459 modifier records, serialized UI strings and display fields across 316 JSON TextAssets. Eighteen strings retain Chinese only for original creator identities or examples of the original chat-command syntax. The fourteen additional catalog strings were checked for creator names. Editable fields, identifiers and non-display strings are outside this census.
- Signatures, certificate, manifest, ZIP integrity, duplicate entries, embedded managed-file hashes and 16 KB ZIP alignment.
- Both ARM64 and ARMv7 English bridges compile. Original native entries compare byte-for-byte.
- Defender reports no threats; the APK hash is unchanged by scanning.
- Emulator startup confirms the typed modifier hook, rendering and the stock 4.2 movement path. Restored 4.1 metadata and all three managed Almanacs refresh to the exact 4.2 manifest hashes. Installed APK identity is checked by SHA256.

Correction from the pre-release 2 investigation: the serialized inventory's 245 decode failures are not all missing-resource failures. Only six report missing offline built-in-resource dependencies; the APK itself includes those resources. The other failures involve unsupported or mismatched offline type trees, including managed references. All 245 component payloads remain byte-identical to the original 4.2 APK. The bounded-prefix audit subsequently recovered 94 display occurrences from 43 NewPVZ assets without rewriting their gameplay data. See `scripts/inspect_42_unity_failures.py` and `assets/parallel-adventure-4.2-review.json`.

Some baked artwork, including the Parallel Adventure portal lettering, retains its original lettering. Creator names are intentionally preserved. Emulator checks do not constitute physical-device or exhaustive gameplay testing of every new mode.

## Reproduction

`assets/prerelease1-4.2-review.json` contains source-guarded text updates, dictionary differences, new Almanac entries and typography guards. `apply_42_metadata_review.py` checks both the complete original source and candidate literal before replacing reviewed display text; it rejects source drift and format-argument changes. `stage_42_runtime.py` verifies the previous public EN APK before staging dictionary changes; its output was compared byte-for-byte with the packaged dictionary. `apply_42_review.py` applies the final display review to the validated font/audio/artwork checkpoint. `generate_modifier_titles.py --check` verifies the generated header. `build_42_apk.py` verifies the original APK and final bundle audit before building and signing both bridge ABIs.

Title lookup is a bounded binary search inside two specific display paths. Existing bounded caches and non-CJK fast paths are retained. Native compilation uses two workers. No translation service is added to the game.
