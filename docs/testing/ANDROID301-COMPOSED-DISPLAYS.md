# 3.0.1 composed-display corrections

Prepared December 3, 2026 against immutable English pre2. The tested candidate
is approved for publication as GitHub pre-release `v3.0.1-release-3`.

## Report and cause

The reported Abyss Level Statistics screen translated its heading but retained
Chinese for time, kills and reward rows. Stock `AbyssSettlementMenu.InitSettle`
assembles source metadata fragments with a final LF. Six inherited full-panel
rules matched only particular layouts without that final LF. The renderer's
line fallback removes each terminator before looking up the line; the newer
numeric fragment rules required the terminator. Testing metadata fragments
individually therefore failed to exercise the actual assembled panel.

The earlier 6,866-occurrence census remains useful for its recorded inputs. Its
zero remaining visible-field count did not establish complete coverage of all
runtime compositions. This update adds those missing tests rather than treating
the previous count as proof that every possible display was translated.

## Change

`fix_composed_displays.py` adds 16 exact aliases and 43 whole-display rules:
29 normalized line variants and 14 typed templates. It removes six redundant
monolithic result rules, which also used the inconsistent term Plant Food for
Chlorophyll, and repairs double-escaped tokens in two Odyssey completion rules.

The review covers first/repeat-clear rewards, difficulty rewards, remaining
mowers, total rewards, wave and plant limits, color-bearing live stats, named
final hits, damage/shield/cooldown labels, modifier ownership counts, and garden
or equipment growth, quality, stage, value, level and durability fields. Both
leading and trailing newline fragments are included. Existing known English
translations and plant names are reused. Color tags and numeric values are
preserved. Unknown CJK names/quality/stage values are rejected by the existing
reviewed-template guard, rather than consumed by an unrestricted replacement.

There are no renderer, Java, DEX or native changes. Matching remains whole-display
or whole-line, input fields remain excluded, and the existing bounded caches
remain intact. No scene scan, polling or new runtime hook is introduced.

## Verification

- Real Java renderer: 203 composition fixtures pass, including all 41
  single-line metadata fragments with boundary newlines. The immutable pre2
  dictionary fails 129 of the same checks, including terminology or separator
  differences as well as untranslated Chinese.
- Existing census: 6,866 occurrences and 66 regression fixtures pass. Its
  exclusions remain 41 internal component names and 20 BCL calendar literals.
- Repair pass is idempotent. Original dictionary entries are preserved; the
  removed rules are precisely the six source-defined result layouts.
- Portal: stock `AbyssSettlementMenu.InitSettle` rendered repeat-clear and
  first-clear Extreme Mode panels in English, with the longest eight-line
  reward layout fitting the parchment. A private, local-only fixture invoked
  the stock method on an initialized board, without playing every stage.
  Fixture code is absent from the candidate. These layout captures precede the
  final nine independent modifier/garden/equipment template additions; the
  final Java checks cover the complete dictionary.
- Final production candidate is reinstalled and its installed SHA256, startup
  dictionary count and logs checked. The current user save and power settings
  are restored afterward. Only Odin2 Portal is used.
- Signatures v1/v2/v3, pinned release certificate, package30 identity, original
  launcher label, ZIP integrity and 16 KB alignment pass.
- Byte comparison permits exactly the dictionary and manifest version marker
  to differ from pre2. All game assets, music, original native libraries, DEX,
  metadata, artwork and the scoped Abyss 17/27 repair remain byte-identical.

The full device save and device identifiers stay local. Compact evidence is in
`3.0.1-composed/`; generated dictionaries, APKs and private fixtures are not
committed. The candidate is versionCode 3010003, versionName `3.0.1-30-pre3`.
It has the same aligned APK byte size as pre2. This pattern audit does not claim
to prove every possible runtime value or unrelated screen is English.

## Reproduction

Run `fix_composed_displays.py --input <pre2-dictionary> --output <dictionary>
--report <changes-json>`, then `render_census.py` with that work directory and
`audit_composed_displays.py --dictionary <dictionary> --work <tests-directory>
--inputs <original-inputs-json>`. The packager requires matching successful
census and composition reports and the pinned pre2 APK. The local Portal
fixture and signing material are intentionally excluded from public source.
