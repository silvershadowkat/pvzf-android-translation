# Superseded by the pre-release 6 audit

The initial findings below led to the wider source/pattern audit and stat-template corrections. See [the final pre6 audit](ANDROID42-PRE6-AUDIT.md).

# Odyssey Evolved follow-up, December 1, 2026

## Confirmed on Portal

The updated mode is reached through Recommended Levels, Odyssey: Evolved OVERHAULED. Its tile retains an inherited `(Untranslated)` annotation. The current English build translates much of the mode already, so that annotation needs a separate coverage decision after further testing.

Visited save selection, difficulty selection, leader preview, the between-round shop, card list and a basic equipment hover panel. Difficulty, leader descriptions, shop stats and Tactical Knife's hover description appeared in English. Several long leader names nearly fill their cards. The Firnace shop preview also floated above its card; this is recorded as an observed layout issue, with no attribution to translation without an original-build comparison.

Confirmed Chinese: `位置：出战卡槽` on the three active cards. The bench counterpart was English. Screenshot evidence is retained in the task workspace at work/odyssey42/card-location-chinese.png. No S26 testing or installation occurred.

Equipment sampling used a disposable clone of a game-created run with six valid basic equipment IDs from TravelRogueEquipmentId. It did not alter gameplay code. Crafting was attempted but no confirmation/preview was captured, so it is not marked verified. All original accessible Portal save files and stay-awake settings were restored afterward. The captured log tail contained no fatal/JNI/null-reference crash signatures.

## Cause and prepared correction

The dictionary contains `\n位置：出战卡槽` with the correct English value. A combined stats panel is split into complete lines by the renderer, so the newline-prefixed dictionary key cannot match that location line. An isolated-literal census therefore reported this fragment as translated while the actual assembled panel still displayed Chinese. The earlier audit's static coverage was insufficient for this case.

The same pattern identifies 107 unambiguous complete-line aliases, each derived from an existing English translation by removing boundary whitespace only. Sources with format placeholders, embedded line breaks, conflicting targets or unbalanced styled spans were excluded. Plant names, abilities, values and parser identifiers are not newly assigned or rewritten. Original dictionary entries are retained.

`assets/odyssey-4.2-line-review.json` records the exact existing entries supporting every alias. `scripts/apply_42_line_review.py` checks that provenance before staging the dictionary. This introduces no native/Java runtime change, hook, scene scan or polling.

Tests: all 2,668 actual Java display fixtures passed, including 321 new standalone, LF and CRLF composed-panel cases plus all 2,347 pre5 cases. General display behavior and eight managed-refresh checks also passed. The guarded staging script reproduced the tested dictionary byte-for-byte.

Status: prepared and host-verified for the next candidate. The corrected dictionary has not yet been packaged or visually verified on Portal. No new release was created; pre5 assets and tags remain unchanged. Later work should include overflow cards, equipped-card descriptions, crafting confirmations, higher-tier equipment, investments, encounter choices, hex rewards and end-of-run summaries. The mode is not declared fully audited from this initial visit.
