# Full 4.2 catalog audit

Historical baseline audit. Its findings and broad candidates have now been remediated or explicitly triaged for pre-release 7. See ANDROID42-PRE7-AUDIT.md and the guarded review asset for final changes. The findings below describe the original pre-correction English.

## Coverage

| Area | Records |
| --- | ---: |
| Plants, including normal, TD, Odyssey and special forms | 762 |
| Zombies, including normal, leaders and evolved forms | 242 |
| Odyssey modifiers, unlocks and investment entries | 525 |
| Abyss modifiers | 66 |
| Shooting Almanac entries | 88 |
| Mechanics pages | 48 |

All 3,774 plant/zombie display fields were enumerated. All source fields, names and IDs match the original Android 4.2 catalog. Current English was read from the actual staged review bundle and managed Almanac overrides. Every record has source/current text and hashes in full-audit.json. All 609 explicit recipe blocks were checked against established catalog ingredient names; that name check does not certify quantities or recipe headings.

Blooms 4.2 remains at 9c563b845773ba4d3c0e4f64ef4fb0a05ab623a7. Its English translation files have not caught up with all current source changes. The existing English Shooting file has 79 entries and 113 plant configurations against 88 and 121 in the current source. However, our actual bundle preserves all 88 entries and 121 configurations, and all nine source-only entries already have English. Upstream coverage lag must not be mistaken for nine missing in-game records.

## Confirmed findings

- **Plants / Cherry Bomb:** Blast radius is 1.5 tiles in current source; English says 1.375.
- **Plants / Potato Mine:** Blast radius is 0.74 tiles, restricted to one lane; English says 0.68.
- **Plants / Fume-shroom:** Fume range is 4.5 tiles; English says 4.
- **Plants / Tangle Kelp:** Recharge is 30s; English says 50s.
- **Plants / Frozen Giftbox:** Recharge is 30s; English says 15s.
- **Plants / Doubleblast Passionfruit:** Normal attack interval is 3s, not 1.5s. Both attacks add damage equal to 20% of current Type I armor HP. The giant seed deals 40 damage and shrinks size and HP to 0.7 times. Existing prose describes different armor mechanics and omits shrinking.
- **Plants / Obsidian Barley:** Recharge is 70s; English says 60s.
- **Plants / Queen Endoflame:** Recharge is 90s; English says 30s.
- **Plants / Swordsage Starfruit:** Recharge is 50s; English says 30s.
- **Plants / Ultra Mecha-nut:** Source says healing by other plant types heals this plant equally, with 10 times healing from non-defensive plants. English instead describes 10 times healing from metal objects compared to Giga Mecha-nut.
- **Plants / Frost Gloom-shroom (TD):** Source describes four fume pulses within a 1.5-tile radius per attack. English damage omits the four-pulse factor and its ability description omits pulse count and range.
- **Plants / Gutsy-shroom (TD):** Fume range is 4.5 tiles; English says 4.
- **Plants / Threetato Mine (TD):** Source says vehicle contact does not make it burrow. English instead states immediate disappearance on vehicle contact; needs source-aligned wording rather than inventing a replacement behavior.
- **Plants / Bamblotus:** HP and the separate barricade firmness multiplier both use the English heading Toughness. Recipe is incorrectly labeled Tangled Debuff.
- **Plants / Jack-in-the-Box:** HP is 1000 in current source; English says 2000. This is HP, not Coins.
- **Plants / Pickaxe:** HP is 1000 in current source; English says 2000. This is HP, not Coins.
- **Plants / Chrono Core:** HP is 1000 in current source; English says 2000. This is HP, not Coins.
- **Plants / Mecha Fragment:** HP is 1000 in current source; English says 2000. This is HP, not Coins.
- **Plants / Giga Mecha Fragment:** HP is 1000 in current source; English says 2000. This is HP, not Coins.
- **Zombies / Scholar Zombie:** Current source describes body invulnerability and protection against Chill from Freeze buildup while holding a book, then brief invulnerability against new control effects after losing it. English omits the book-held protections.
- **Zombies / Jack-in-the-Box Zombie:** Explosion radius is 1.5 tiles; English says 1.375.
- **Zombies / Mecha Gargantuar:** Source specifies the mechanical head represents the first two thirds of HP, continues after head loss, and lists status immunities explicitly. English omits the head proportion and continuation behavior.
- **Zombies / Giga Mecha Gargantuar:** Source specifies the mechanical head represents the first two thirds of HP. English omits it.
- **Zombies / Dr. Zomboss:** HP is 45000; English says 60000. Current source explicitly restricts targeting and damage to the leaning phase; English also retains unsupported source-absent old claims.
- **Zombies / Dr. Zomboss Auric Prime:** HP is 45000; English says 60000.
- **Zombies / Imperor:** HP is 12000; English says 18000. Source reduction scales per other leader TYPE, whereas English says per other leader present.
- **Zombies / Eternal Wraith:** Attack damage is 1000, non-biting; English damage is 300/1.5s.
- **Plants / repeated_recipe_heading_regression:** Fusion Recipe is mistranslated as Tangled Debuff inside plant info.
- **Mechanics / 玩法-手套:** Source says both glove types occupy the same cooldown; English says independently calculated cooldowns.
- **Mechanics / 可密植、坚实、金属植物:** Stackable-fusion description omits one other plant on the tile. The metal-plant cherry protection description adds Mecha-nut fragments, whereas source names only buckets and football helmets.
- **Mechanics / 植物机制-寒冷与冻结状态:** Corrupted Garlic/poison prefix, duplicated sentence fragments and a mislabeled Freeze-buildup paragraph. Uses Overheat where the established current source status is Enflamed.
- **Mechanics / 植物机制-水草值:** Corrupted Garlic/poison prefix and malformed Land Kelp explanation can change the meaning of the one-third damage relationship.
- **Mechanics / 植物机制-余烬状态:** Mechanics page calls the status Irradiated while reviewed current plant/modifier descriptions use Embers; terminology needs reconciliation using the same current source identity.
- **Mechanics / 植物机制-中毒状态:** Source says fire damage and Enflamed remove Poison; English only mentions Enflamed.
- **Mechanics / 僵尸机制-三叉戟:** Drenched lasts 5s; duration is omitted. Source distinguishes ice encasement from Freeze for snow tridents.
- **Mechanics / 僵尸机制-防寒等级与冻结:** Current source defines resistance levels and default level zero. English replaces it with an older regular/deep Chill distinction and adds immunity categories beyond this source paragraph.
- **Mechanics / 环境机制-熔岩地块:** Source describes 50 damage per second to zombies as well as plant/pot damage; English omits zombie damage.
- **Mechanics / 胆小菇之梦:** Source gives Repeater forward+up, Split Pea left+right, Gatling forward+up+down. English gives Repeater the Gatling pattern and omits Split Pea.
- **Mechanics / 杂项-配方解锁:** Normal permanent-recipe list contains Stardrop and Pumpkarrier although neither appears in the current source list.
- **Abyss / 52:** Opportunity allows an additional choice on EVEN-numbered levels; English says ODD-numbered levels.
- **Abyss / 37:** Source applies Freeze to zombies in the same lane when the pepper flame burns out. English omits both the end-of-flame trigger and lane restriction.
- **Shooting Almanac / Tactics:Shooting_全能3:** Omnipotence - B overall damage bonus is 30%; English says 10%. The separate respawn reduction is also 30%, so whole-record number-presence checks alone would miss the wrong statistic.
- **Shooting Almanac / Tactics:Shooting_木桩1:** Source says Dummy Zombies instantly kill hypnotized zombies they contact (source has a contact wording typo). English instead claims damage from hypnotized zombies cannot transfer, which is a different effect.
- **Shooting Almanac / Tactics:Shooting_硬化Max:** Source condition is possession of the Counterstrike zombie modifier. English assigns possession to the zombie itself.
- **Shooting Almanac / Tactics:Shooting_系统3:** Uses Dr. Zombie King instead of the established Dr. Zomboss identity.

## Candidate handling and limits

The automated checks retain 333 catalog records for review, including 321 numeric field differences and 50 missing speed-description candidates. These counts are not counts of confirmed errors. Structured stat checks enumerate 1376 labeled fields, with 50 numeric candidates and 125 unmatched labels. Separate cap paragraphs, projectile totals, equivalent fractions and armor labels can be valid explanations.

Representative false positives were checked: Diamond Mine and A.L.E.C. already state their damage caps elsewhere; Ultra Mecha-nut Zombie states its 300 cap in a separate trait; Millennium Dragon has four phases of 15000 HP, so 15000 x 4 is consistent. Cherrizilla distinguishes bite damage from tearing damage. None should be blindly replaced using number-set differences.

The earlier 111-form Odyssey review remains intact. This broader audit establishes that it was not enough to certify the entire English Almanac. A complete census and a zero-Chinese check cannot prove semantic correctness: Omnipotence - B, the glove cooldown rule and the odd/even Abyss rule are concrete counterexamples. No new plant names or abilities were invented.

A stale English description is evidence of a source/translation mismatch. It is not proof of a balance change introduced by the newest dump-only Blooms commit. This is a source/text audit, without playing stages or operating either device. Confirmed issues and remaining candidates must be remediated before pre-release 7.

Versioned evidence: [confirmed findings](ANDROID42-FULL-CATALOG-FINDINGS.json), [verification](ANDROID42-FULL-CATALOG-AUDIT.json). The complete source/current census and candidate lists are retained in the continuation workspace outputs/Full-4.2-catalog-audit-2026-12-02/.
