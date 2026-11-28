# Android 4.1 prerelease 10 translation audit

## Modifier title defect

The 4.1 native `AlmanacBuffMenu.CreateCardUI` and `OnCardClick` call `Lawnf.Before(description, "：")`. A translated description can use an ASCII colon, leaving the complete paragraph as the tile caption. Where the source remains Chinese for later render translation, cutting first loses the body needed to resolve its English name. This explains English bodies alongside Chinese headings. Three Vanguard tiers also share one source heading, so a global heading substitution cannot distinguish them.

A complete-record table provides the canonical Blooms title for 438 metadata descriptions plus the native UltiBuff 52 fallback, using 883 original, stored and translated aliases. Initialization and card-click scopes enable this table only while the Modifier Almanac extracts a title with its existing Chinese separator. Full descriptions are untouched. Unknown complete strings, other separators, callers outside these scopes and header-only strings fall through to the original helper. No enum name, modifier ID, gameplay dictionary, reflection key or shared parser is renamed. The previous UltiBuff 52 unknown-description repair is retained.

The table uses exact source records from Blooms 4.1 ccd24ec9d7d86da4e15967cecbbd7f7b26f6a41d. Two previously reviewed Android description variants retain their canonical names. Eleven achievement/notification fragments that merely reuse a heading are excluded. Source hashes, metadata indices and PC section/IDs are recorded in the provenance file. `scripts/generate_modifier_titles.py --check` validates the generated header. The compiled production resolver passes every alias and explicit scope, separator, unknown-source and Vanguard tier checks.

## Translation review

Temporal Dilation reuses Blooms ultimateBuffs/31 and translates the Android wording: both plants' black holes last twice as long; Cosmo-pult gains 2% damage for every second active. Plant names are existing canonical names. The standard modifier screen and the Almanac use the same full-description translation.

All four upstream field changes since prerelease 9 were reviewed: Total Firepower wording, Fast Points name/description and Whims of Fate notification wording. Three already-English metadata display literals are updated with original/previous/hash/argument guards because the renderer deliberately skips English strings. The runtime dictionary retains prior keys and adds the missing description and 46 straightforward equipment/reward/card messages. Internal identifiers, developer logs, event command parsers and uncertain character/item names are not blindly translated.

The broader census inspects 306 cached JSON TextAssets, replaying guarded prerelease 9 edits, and sends 5,966 display fields through the actual release Java translator. All 4,297 fields in the plant, zombie, Mechanics and Gods catalogs remain English. Fourteen other fields contain Chinese creator names only, preserved as credits. In particular the trident article is already translated in prerelease 9 and remains present in the embedded and managed Mechanics copies. The separate 438-description census has no remaining Chinese. A 2,098-candidate metadata review remains a discovery aid, not proof that every generated screen or optional mode is translated.

## Package checks and limits

Each edition derives independently from its matching immutable public prerelease 9 APK. The complete Unity bundle and all managed Almanac files remain byte-identical. Only three reviewed metadata display slots change; all 32 present protected parser/identifier slots remain intact. Exactly six APK entries change: Android version manifest, metadata, dictionary, managed integrity manifest and the two rebuilt translation bridge libraries. Original game native code, DEX, music and recognition assets/lifecycle remain unchanged. The vehicle grounding and sprite corrections remain in the current bridge source. Startup experiments remain disabled.

Both ARM64 and ARMv7 bridges compile. Host tests cover the native resolver, 94 Python checks, 552 Java fixtures, managed refresh and actual-APK stale-file restoration. Signatures, compression, full entry deltas and 16 KiB alignment are verified by the packager. Final results and hashes are in the release build record. No APK was installed and no device or emulator was operated for this revision, as requested. Android runtime rendering and 32-bit device behavior have not been smoke-tested for this revision; host tests do not establish exhaustive gameplay coverage.
