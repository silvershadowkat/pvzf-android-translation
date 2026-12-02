# Android 4.2 pre-release 6: Odyssey audit

## Pattern and source analysis

This audit uses code/data patterns, not a stage-by-stage playthrough. ARM64 literal-slot relocations were resolved against the original 4.2 metadata and matched to method RVAs from the matching dump. The scan covers all Travel-prefixed classes and MultipleChoiceMenu3, including generated closures, coroutines and catalog constructors. Direct calls into shared interface/save helpers were followed as well. No long method was skipped; the TravelDictionary constructor alone contains about 40 KB of native instructions.

The resulting census covers 1,621 methods in 234 classes and 1,586 referenced literals, of which 1,343 contain Chinese in the original game. These include difficulty and leader previews, card quality/slots/overflow, equipment/stat tooltips, crafting confirmations, shops and odds, encounters, gifts and consumables, hex choices, ordinary/prismatic investments, income/damage summaries, saves, and the original development console. Method and source provenance is recorded in the review asset; scripts/audit_42_odyssey_native.py reproduces the read-only native-reference scan.

5,208 deduplicated probes cover original/current literals, trimmed boundaries, numeric formatting and LF/CRLF panels combining descriptions with other text. Current payload probes were distinguished from original Chinese strings that the shipped metadata already replaces. Unexpanded format templates and synthetic nonnumeric counts are not counted as actual rendered notices. After the corrections, no valid current display probe in this set retains Chinese. The remaining resource key UI/TravelRogue/究极模仿者 is intentionally preserved; it is an asset lookup, not a player label.

## Corrections and validation

298 exact display edits comprise 289 new aliases, eight corrected stat/effect templates and the Odyssey tile annotation. Eleven bounded numeric/template rules handle formatted forms. The original 107 boundary aliases are extended with matching complete lines from existing paragraphs and 88 source-reviewed lines where the previous English translation joined multiple source lines into one paragraph. Established names and descriptions were reused. Ability values, conditions, caps, intervals and tiers were checked against the original source; no plant names or effects were invented.

The key failure was composition: a newline-prefixed fragment or complete paragraph translated alone, but failed when embedded in a larger panel and split into individual lines. The prior static literal census could not establish assembled-panel coverage. Tests now cover those actual assembly forms.

StatLine joins six separately formatted fields with full-width spaces. Its percent format is P0, so tests include actual percent signs, grouping and signs rather than replacing every slot with an untyped word. Six label templates and two related effect templates are corrected directly in metadata. Two stat fields had incorrectly inherited an undiscovered-plant heading. Whole-source guards check their original text, previous English value and format arguments. Only the eight reviewed literal values change.

3,274 actual Java display regressions passed, including all historical/current pre5 cases and the new composed/percent-format cases. Eight managed refresh checks and 115 Python tests passed. English-only identity cases were removed from the regression set rather than used to inflate the count. Both public APKs were installed on Portal and their final hashes verified. A disposable game-created save clone exposed equipped cards for a menu check; Location: Active Slot, the corrected stat row and its effect paragraph rendered in English. The extracted metadata hash matched the final packaged metadata. Original saves, identities, stay-awake and screen-timeout settings were restored afterward. No progression playthrough or S26 gameplay testing was used.

## Integrity and efficiency

Exactly four payload entries differ from the matching pinned pre5 APK: AndroidManifest.xml, the language manifest, translations.json and global-metadata.dat. Every other APK entry is byte-identical, including both DEX files, all native code, the Unity bundle, fonts, artwork, audio and AI/ORT/model libraries. ZIP compression methods, certificate continuity and ZIP/ELF 16 KB alignment are verified. No new runtime hook, polling loop, pointer or scene-object cache is introduced.

The verified metadata-tail compactor removes superseded trailing literal blocks. Metadata shrinks from 19,023,746 to 16,824,978 bytes. Every other active section retains its original offset and bytes; literal counts, protected runtime keys and the eight changed slots are checked after compaction. The APK builder also rejects any unintended compression-method or payload change. Final checksums, scans and device preservation checks are recorded in RELEASE-BUILD.json.

## Remaining lettering and limits

Original contributor names, actual Chinese command examples, identifiers and resource paths are retained. The [retained image inventory and previews](ANDROID42-PRE5-AUDIT.md#known-retained-image-lettering) remain applicable, including legacy Odyssey/travel key texture 4026; no artwork was redrawn in this revision. Existing alternate/legacy images can be reviewed separately with the user.

This is a comprehensive source/pattern audit of the identified mode paths, not proof of every possible user-created value, locale, network response or runtime state. Unknown names are retained rather than guessed. The sampled Firnace shop image floating above its card remains an observed original-layout issue without an original-build comparison; gameplay rendering was not changed to address it. Blooms 4.2 was rechecked and remains at 9beca3383aa8a2b0c5b22a2dd20d8d7c3f54d0b9.
