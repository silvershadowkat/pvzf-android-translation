# Android 4.2 pre8 live Plant Info validation

## Exhaustive data-path checks

`ANDROID42-PRE8-LIVE-PANELS.json` records each plant identity, original configuration hash, native output and rendered output. The original Android 4.2 bundle supplies 782 classic PlantDataAsset records. All 762 Almanac plant IDs have a matching record; twenty additional records are internal actions or synergy entries. Namespace filtering distinguishes these configurations from the unrelated NewPVZ PlantDataAsset schema.

A temporary Portal-only native diagnostic invokes the original `PlantDataMenu.GetPlantInfo` for every configuration using isolated controlled field objects. Each ID receives three cases: current serialized base fields, deliberately changed positive/negative/decimal fields, and zero/empty fields. All 2,346 calls complete without a managed exception. The diagnostic also calls the original scoped `Lawnf.GetName(PlantType)` and sends the parsed labels and values through the production JNI/Java translator. All 762 catalog names match, and all captured names and rendered stat rows are English. Native format rounding is preserved, including a 3.14-second attribute countdown rendered as 3.1 seconds, a 0.375-second interval and a -25% speed bonus.

The verifier checks per-ID coverage and rejects missing/duplicate cases, changed numbers, missing rows, spurious zero-value rows, managed exceptions, Chinese output and mismatched names. HP header strings receive additional translation-identity checks for full, damaged and overhealed values. These do not substitute an Almanac base value for an actual game field.

## Native and secondary text review

The original GetPlantInfo and BuildModernStats implementations are traced. The formatter reads current plant fields and TravelMgr values; BuildModernStats splits the source protocol on newline and U+FF1A before constructing labels. Those templates and separators remain protected. Plant-specific initialization, upgrades and modifier changes continue to feed the original live fields.

A literal-reference census follows 60 methods in the PlantDataMenu/PlantInfoHover path and shared helpers, finding 124 distinct literals. Sixteen stat-producer literals are handled as parsed protocol rather than whole display strings. The remaining 108 instantiated literal cases, including equipment, ingredients, sync status, empty states and editor controls, pass through the actual Java translator without remaining Chinese.

Eight scoped stat label bindings are reviewed in `assets/prerelease8-4.2-live-panel-review.json`. Existing global stat labels and dictionary rules are unchanged. The native resolver accepts only exact short parsed labels and applies them only within PlantDataMenu. Damage Bonus retains the earlier contextual collision repair; seven other labels gain clearer direct wording. Numerical values, hidden-row conditions and formatting are unchanged.

The representative Sandbox check also exposed two Sun-entry prompts hidden by the input-field rendering guard. Serialized asset inspection identifies their initial text and TMP's trailing U+200B caret character. Four guarded dictionary aliases cover the plain and caret-padded forms. One older alias incorrectly called the amount a multiplier; the game field is the integer `dropSunPerPlant`. The render guard now distinguishes the separate placeholder component from entered text. For the two named Sandbox integer inputs, it also permits only their exact unfocused initial prompt. The stored input text is never rewritten. Other values, focused input and unrelated input objects remain protected. Native tests cover both identities, numeric values, suffixes and unknown inputs.

## Scope and limits

This verifies the shared live-panel formatter/render data path individually for every configured plant ID. Controlled field objects are not spawned combat plants: these tests do not execute every prefab's Awake, simulate every upgrade or validate every combat effect. They also do not provide a screenshot of each panel or enumerate every possible equipment/loadout combination. Per-configuration records and targeted UI checks distinguish what was executed from static evidence.

Icicle-shroom was checked against both versions: original 4.1 configuration used 2.25 seconds and 50 Sun; original 4.2 uses 1.5 seconds and 75 Sun. Pre7 already reflects the current interval. The old screenshot is not used to undo that source change.

## Package integrity

Both editions derive independently from their immutable matching pre7 packages. Only five non-signature entries change: Android version manifest, translation dictionary, managed integrity manifest and the two translation bridge libraries. All other entry bytes and compression methods are identical, including original game native libraries, public DEX, metadata, full Unity bundle, managed Almanacs, audio, artwork and recognition models. Both bridge ABIs compile. Diagnostic code, capture loops and test inputs are absent from the public libraries; there is no background audit or per-frame numeric recalculation in the release.

Final verification counts, device restoration and hashes are recorded in the verification and release-build JSON files. Public tags remain immutable.
