# Delivered in pre-release 5

The historical initial fix below was superseded by known-ingredient render validation without ancestry dependence. Both EN and ENAI were verified on Portal and published in pre-release 5. See [the final audit](ANDROID42-PRE5-AUDIT.md) and [publication proof](ANDROID42-PRE5-RELEASE-BUILD.json).

## Initial investigation record

# Parallel Adventure fusion tooltip follow-up

Confirmed December 1, 2026 from S26 screenshots `Screenshot_20261201_165954.jpg` and `Screenshot_20261201_165958.jpg`.

The Repeater tooltip showed `豌豆射手 + 豌豆射手`; Gatling Pea showed `豌豆射手 + 双发射手`. Their established English ingredients are Peashooter + Peashooter and Peashooter + Repeater. Existing recipe context checks matched the card components, but the tooltip materials text is a separate field owned by `NewPVZ.InGameUI`.

The render path now also requires identity with the live HUD's `fusionTooltipMaterials` field. It does not translate arbitrary HUD text or rewrite source recipe data. Current 4.2 code confirms that `ShowFusionDetails` joins routes with newlines, and `FusionRecipeDisplay.GetMaterials` uses either ` + ` or ` → ` according to the recipe. The scoped Java recipe parser now handles both operators and multiple routes, preserves order and line endings, and only accepts known catalog ingredients. Unknown names, numeric expressions and malformed panels remain unchanged. Existing editable-input exclusion, bounded display cache and managed-handle lifecycle are retained. There is no new hook, update loop, scene scan or retained HUD pointer.

Verification: both Android ABIs compile; 115 Python tests pass; 576 current/historical display fixtures pass with the seven source-reviewed 4.2 replacements applied, including nine new tooltip cases; general Java translator and managed-refresh checks pass. Initial historical-fixture runs lacked the pre1 4.2 expectation overrides; those harness inputs were corrected rather than altering the translator's established Fast Points output. The English ingredient names already present in the recipe catalog also normalize correctly.

Status: source prepared for the next build. No APK was rebuilt, published or installed for this follow-up, and no device was operated beyond reading the two requested S26 screenshot files. Portal visual verification remains pending. Published and installed pre-release 4 APKs are unchanged. The next APK build MUST recompile `classes2.dex` as well as both native bridges; the pre4 packaging script retained the previous DEX and alone would omit this Java change. Keep the pre4 tag and release assets immutable.

New cases are in `assets/parallel-tooltips-4.2-review.json`; the existing `scripts/test_41_display.py` runner accepts them through `--extra-fixtures`, after the current-version reviews.
