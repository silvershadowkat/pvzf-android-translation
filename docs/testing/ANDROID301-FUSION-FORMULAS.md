# 3.0.1 fusion formula restoration

Prepared December 4, 2026. Local pre4 candidate only. Portal is unavailable,
so no device test or publication has been performed for this candidate.

The original 3.0.1 `LawnStrings` catalog contains 464 entries. Its 339 fusion
recipe sections and 20 conversion recipe sections were omitted from the
historical English descriptions imported for pre1. This is a catalog-data
omission, rather than a hidden label or an input/render-hook failure.

`restore_fusion_formulas.py` restores those 359 sections using the original
recipe text and stable plant IDs. Ingredient names come from the existing
English catalog and reviewed dictionary aliases. Golden Cabbage's shortened
Chinese alias is resolved to catalog ID 1135. Bucket, Football Helmet,
Jack-in-the-Box, Pickaxe and Chrono Core reuse existing item labels. Mechanical
bowling fragments are named for the corresponding Mecha-nut Zombie and Giga
Mecha-nut Zombie. Source conversion actions are kept literally as Shovel.

The translator preserves ingredient order, multiplication counts, Titan
infinity markers, conversion arrows, base qualifiers and seed packet/fertilizer
alternatives. It does not use whole-recipe dictionary entries, some of which
are unlock/challenge messages. Unknown ingredient tokens cause a failure.

Each new recipe is placed near the top of the detail description, after the
short introduction and before later stats. Formula labels and values use the
existing black and dark-red catalog typography. No new plant, ability or
formula is invented. The other 105 entries have no recipe section in the
original and remain exactly unchanged. Existing descriptions, name fields,
IDs, costs and flavor text are preserved for all 464 entries.

## Offline verification

- All 464 entries checked; 339 fusion and 20 conversion formulas restored.
- Every source operator, quantity, base marker and upgrade alternative retained.
- Eleven independently specified example formulas pass, including basic fusions,
  quantities, item fusions, upgrades, Titan fusions and conversions.
- The pass is idempotent, and an intentionally unknown ingredient is rejected.
- Reopened bundle: 157,110 objects checked. Only the `LawnStrings` TextAsset
  changed; all other raw serialized object hashes match immutable pre3.
- APK permits exactly two changed entries: `data.unity3d` and manifest version.
  Native libraries, DEX, metadata, runtime dictionary, music resource, audio
  clip objects, artwork and the Abyss repair remain unchanged.
- ZIP integrity, v1/v2/v3 signatures, release certificate, original launcher
  label/package identity and 16 KB alignment pass.

Local candidate SHA256:
`e60a217fcda8476d29d24686b547eeafc7f0ccae30f44aada958c6f6ca044b4d`.
VersionCode 3010004, versionName `3.0.1-30-pre4`. Do not publish before the
Portal almanac layout/pagination checks. Existing pre3 remains public.

The preceding I, Zombie investigation is separate: stock stage text passed its
offline checks, with a custom difficulty -1 translation gap and three multiline
footer risks recorded locally. Those are not changed by this catalog repair.

Compact evidence is under `3.0.1-formulas/`. Extracted catalogs, bundles,
generated dictionaries, APKs, tool output and signing material stay outside Git.
