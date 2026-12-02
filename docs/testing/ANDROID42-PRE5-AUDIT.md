# Android 4.2 pre-release 5 audit

## Scope and evidence

The audit examined all 236,511 serialized objects, including all 21,921 MonoBehaviours regardless of enabled state, nested TextAsset fields, metadata literals, enum names and aligned UTF-8 strings recoverable from every one of the 245 component decode failures. These failures are offline type-decoder limitations, not missing game components. Raw component payloads were not rewritten.

The actual Java display translator was run over 8,212 CJK-bearing source inputs. Source-reviewed additions cover 117 previously untranslated occurrences with 92 exact aliases and one anchored displayed-timestamp rule. The final census retains 1,534 CJK-bearing results: 450 enum identifiers, 509 metadata literals, 363 decoded component fields, 158 recovered raw-component strings and 54 TextAsset fields. These counts include internal names, notes, logs, parser/resource keys and intentional original lettering; they are not 1,534 confirmed untranslated visible labels. See ANDROID42-PRE5-CENSUS.json.

Remaining text was reviewed by source context. Internal identifiers, original contributor names, literal Chinese chat commands and level-creator examples that require a precise internal lookup name remain intact. The audit did not prove that every possible gameplay/progression state has been visited. Further screenshots of visible Chinese remain actionable.

## Translation decisions

Talent hover text now resolves spelling variants to the existing Berserker I/II labels. Numerical effects are preserved. The talent 36 typo was matched through its stable identifier, cost and PlantType.SuperTorch icon to the existing Hydra Kelp & Infernowood unlock text. Twenty-seven evolution route labels use the established catalog name of their actual terminal PlantType. Terrain and editor dropdown words are translated only at display time. Detailed While/condition/list/number-conversion help preserves timing, limits and examples, using existing Periodic Cycle, Repeat Until and Condition Branch terminology.

Detached fusion panels are handled without requiring a shared card ancestor. The Java validator accepts complete known-ingredient recipe panels, preserves multiple routes, ordering and + versus directional arrows, and rejects unknown names and malformed/numeric expressions. Original values are restored after rendering and editable fields remain excluded. There is no new scene scan, polling loop or scene-object cache.

## Known retained image lettering

All 4,342 Texture2Ds were inventoried; 382 candidates selected by Chinese names, UI names and label-like aspect ratios were visually reviewed across ten contact sheets. The dynamic Hanyi font atlas could not be decoded as an ordinary stored image. Texture names alone do not establish visible Chinese.

The following retained artwork contains Chinese. IDs are Texture2D path IDs in resources.assets; normal/highlight variants are listed together. The preview shows the relevant effective sprite images. No artwork was changed in this release; these can be redrawn after supervised review.

| Artwork | Texture IDs |
| --- | --- |
| Store key, normal/highlight | 1236, 1622 |
| Start Adventure signs | 1697, 2960 |
| Mini-game signs | 2966, 3055 |
| Alternate Almanac book | 2540 |
| Odyssey/travel key | 4026 |
| Legacy main-menu background/grave labels | 3623, 4187 |
| Old Fusion v3.7 banner | 3115 |
| Decorative projectile/body-damage lettering | 1364, 1639, 3365, 3857 |

![Retained artwork inventory](ANDROID42-PRE5-RETAINED-ART.jpg)

No direct serialized references to the examined legacy sprite variants were found in the checked MonoBehaviours/SpriteRenderers. This does not prove they are unreachable: dynamic loading and alternate states remain possible. Modern main-menu and Parallel Adventure portal labels were previously observed in English.

## Verification

Both EN and ENAI fusion tooltips were observed in English on AYN Odin 2 Portal: Repeater, Gatling Pea and additional recipe cards, with English introduction/map text. The final package runtime DEX and both native bridges were byte-compared with those tested candidates; only reviewed dictionary/help wording changed afterward. Original Portal save files and stay-awake settings were restored, and installed final APK hashes were checked.

2,347 Java display fixtures passed, including all 29 known ingredient names paired with each other for both operators (1,682 combinations), historical regression cases and the new aliases. Eight managed refresh checks preserve save/settings/unknown fixtures. All 115 Python tests and three native cache/field/music checks passed; the music test covers 100 transitions.

Both packages are signed with the established certificate and verified for ZIP and ELF 16 KB alignment. Exactly six payload entries differ from their matching pinned pre-release 4 inputs: manifest, language dictionary, language manifest, display/bootstrap DEX and two translation bridges. Every other entry, including original game DEX, Unity bundle, metadata, game native libraries, audio, model and ORT libraries, is byte-identical. No runtime diagnostics or private drawer sources are included in public builds. Source hashes, final APK checksums, scans and device verification are recorded in RELEASE-BUILD.json.

Blooms 4.2 was checked against the upstream repository and remains at 9beca3383aa8a2b0c5b22a2dd20d8d7c3f54d0b9. No new upstream translation update was available.
