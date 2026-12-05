# 3.0.1 pre4 ready for authorized publication

December 5: final APK is
`bd70dccf2efd4d511247f5e30f7cb1a014b3a974d04d1ad490f840a068c1370a`.
Portal installation/hash, startup/relaunch, named main/related almanac cards,
recipe visibility, description page turning, headings, Settings, Help,
Mechanics, modifiers and Odyssey selection checks pass. Original save bytes
and power settings are restored; app closed. No checked managed/fatal errors.
Native ARM64 was exercised on Portal; ARMv7 was built/audited offline.

The user explicitly authorized release when ready. Publish only
`v3.0.1-release-4` as pre-release, without moving the latest 4.2 download or
any previous tag. See `docs/RELEASE-NOTES-3.0.1-PRE4.md` and
`docs/testing/ANDROID301-MOBILE-FONTS.md`. The final follow-up adds an
AlmanacCard.Start-only name callback and 241 reviewed layout/link changes.
No per-frame callback or gameplay card changes. Public source builds reproduce
the exact installed bundle and both plugin payloads. Formula catalog, music,
original native libraries, DEX, metadata and dictionary remain preserved.

## Historical font/icon candidate before Portal follow-up

December 5: the combined pre4 now uses calibrated PvZ2 Regular roles from
4.2 pre6, preserving capital height and vertical metrics instead of replacing
fonts at equal point sizes. All 2,633 TMP component sizing/wrapping fields are
unchanged; 1,757 measured captions are no wider. Exactly 27 reviewed objects
change from the formula-only bundle. Original CJK/numeric fallbacks remain;
one shared atlas has one dynamic writer. No runtime hook or polling added.
The existing launcher flower has a transparent bottom-right 3.0.1 badge at
all six original densities. See `docs/testing/ANDROID301-MOBILE-FONTS.md`.

Combined signed candidate SHA256:
`d883af140413fda2b922e4835047ef36329c8e3d342a2a9342d32cba9971e5af`,
in this chat's `outputs/fontstyle301-pre4/`. Signatures, alignment and exact
seven-entry APK delta pass. Formula catalog, music, native/DEX/dictionary,
metadata and manifest are unchanged from the formula-only pre4 below.
Offline metrics do not replace actual rendering checks. Portal is NOT FREE;
do not operate it until the user says available. Pending checks include
buttons, long descriptions/recipe pagination and launcher badge readability.
No pre4 device test, GitHub push or publication yet. Preserve public pre3.

## Earlier formula-only baseline

December 4: all 464 plant entries audited. Restored 339 original fusion recipes
and 20 conversion recipes omitted by the historical English catalog. 105 entries
without source recipes remain unchanged. Original quantities, base/upgrade notes,
Titan operators and conversion arrows are preserved; ingredient names reuse
the established English catalog/dictionary. Descriptions and other fields are
unchanged. Unknown ingredients fail closed and the pass is idempotent.

See `docs/testing/ANDROID301-FUSION-FORMULAS.md`, `3.0.1-formulas/` and the four
new helpers under `scripts/legacy301`. The signed local pre4 candidate is
`e60a217fcda8476d29d24686b547eeafc7f0ccae30f44aada958c6f6ca044b4d`, under
this chat's `outputs/formulas301-fix/`. Only LawnStrings changes among 157,110
Unity objects, and only the bundle/manifest change in the APK. Signatures,
alignment and offline catalog audits pass. Music, native/DEX/dictionary,
artwork and Abyss repairs are unchanged.

The user corrected their availability answer: PORTAL IS NOT FREE. Leave it
untouched until they say it is available. No device testing or publication of
pre4 yet. Next step is actual almanac recipe/pagination/long formula layout
checks on Portal, using a fresh current save/settings baseline. Public pre3 is
already published at `v3.0.1-release-3`; preserve it and all4.2 work.

# Historical 3.0.1 composed-display correction: pre3

The reported Chinese Abyss results screen was a runtime composition gap: final
LF prevented inherited panel matches, while the line fallback removed LF that
numeric fragment rules required. `scripts/legacy301/fix_composed_displays.py`
adds 59 reviewed exact/rule variants, removes six redundant result rules and
repairs two Odyssey completion patterns. Its broader audit covers leading-LF
modifier/garden/equipment fields too. See
`docs/testing/ANDROID301-COMPOSED-DISPLAYS.md` and `3.0.1-composed/`.

203 real-Java composition fixtures, all 41 boundary metadata fragments, the
6,866-occurrence census and 66 existing fixtures pass. Candidate SHA256 is
`6d9c1cd5d46302efb5dea74dfae9478fe5b174f6cef1209a0f3f1290fee94eed`.
Only dictionary and manifest version differ from immutable pre2; audio, assets,
all native/DEX and the Abyss repair are unchanged. Portal stock settlement
layout fixtures fit first and repeat clears. The final candidate is reinstalled
on Portal, its hash/startup verified, and the current save and power settings
restored. Private fixture builds were removed, freeing 2.36 GiB. The local
deliverable is under this chat's `outputs/statistics301-fix/`. The user has
authorized publication as `v3.0.1-release-3`; use the verified bytes and preserve
all previous tags. See `docs/RELEASE-NOTES-3.0.1-PRE3.md`. Do not touch
4.2, S26 or other devices.

# 3.0.1 pre-release 2: Blooms music ready for publication

The user requested the matching Blooms soundtrack by default, without a toggle. Sixteen compatible exact-version tracks replace music assets. Rhythm Loon and unmatched Battle are deliberately not remapped. The new APK is `134a3b6adf028901eb4e6581dcf06f6abd7817bf5516010378ffdd6ebc27949c`, package30/version3010002, original label retained. All native code, DEX, metadata, dictionaries and non-audio Unity objects are unchanged from pre1; the Abyss fix remains intact. Music imports use stock playback, no new hooks or polling.

See `docs/testing/ANDROID301-PRERELEASE2-MUSIC.md` and `3.0.1-pre2/`. Final installation/hash and actual audio output on Portal pass. Current user save bytes and power settings have been restored. Public helpers are `scripts/legacy301/build_blooms_music.py` and `package_blooms_music.py`, with explicit input/tool paths and pinned pre1 input. Publish only `v3.0.1-release-2`, without overwriting pre1 or any 4.2 tags/links. Delete task-only audio/build intermediates after retaining the verified deliverable; storage was recently cleaned.

# Historical pre1 checkpoint

# Active isolated work: Android 3.0.1 pre-release 1

Branch `agent/translation-3.0.1-prerelease1`, based on immutable 4.2 pre5. Do not edit the other chat's 4.2 worktree or move its tags/download links. That chat finished pre6 before Portal testing began here.

The user permits complete best-effort English translation, including invented/contextual names, for this older edition only. Use exact-version Blooms commit `dd998bbd5ed82323afdbc2144aeed4d27f3e68d9` plus the pinned public pre5 naming base. Keep package `com.LanPiaoPiao.PlantsVsZombies30`, original launcher label `PlantsVsZombiesRH`, and `30` APK filenames. No AI gameplay or private MOD edition was requested.

The verified Abyss 17/27 initialization repair is in `runtime301/abyss_ghost_fix.inc`. It only bypasses CheckBox during the stock helper's two scripted Ghost Gloom placements. Never inspect that helper's unused `this`: one LTO call site leaves it unspecified. Normal planting and all other placements pass through. Focused Portal tests verified spawns, zombie/wave progress and damage to plants and zombies.

See `docs/testing/ANDROID301-PRERELEASE1.md` and `docs/testing/3.0.1-pre1/`. The 6,866-occurrence Java census and 66 fixtures pass, with no remaining CJK UI fields. Image review covered 2,274 canvases. The complete object audit permits only 1,731 display-object changes out of 157,110. Original native libraries/metadata and gameplay asset data are unchanged. Keep diagnostic mode OFF for publication and test final APK bytes.

Source tooling is `scripts/legacy301`, using `PVZF301_WORK` for extracted inputs/intermediates. Deliverables are outside Git under the project's releases directory. Do not commit generated dictionaries/almanacs, APKs, dumps, extracted game files, raw source textures or signing material. Reviewed English PNGs and compact audit evidence are tracked.

Device policy: AYN Odin 2 Portal only. SDK ADB server port 5039; resolve the serial from local `work/upgrade301/device-original.json` and verify model `Odin2 Portal`. Never use Retroid, S26 or AYANEO. Never reset a shared ADB server. Package 30 did not preexist. Restore the fresh package-30 save and original Portal power settings (stay-awake 0, timeout 60000) after final testing.

Production verification is complete. The final APK is 79afb481a1b474859483bb72d47bad10c079124dfe90afb42840dfaa9ce47c56. Portal installation/hash, startup, English menus, Mechanics fit, Almanac pagination and focused Abyss 17/27 checks passed. The fresh test save and original power settings were restored. Publish only the dedicated `v3.0.1-release-1` tag; no 4.2 tag or latest-download link may move. See device-verification.json for the final layout-only delta and optional Defender scan limitation.

# Historical base: 4.2 English / ENAI pre-release 5

December 1, 2026: full source census, known-recipe tooltip validation without ancestry dependence, 92 exact aliases and one displayed-date rule. Both public editions tested on Portal; 2,347 Java fixtures, eight managed checks, 115 Python tests and three native checks pass. See docs/testing/ANDROID42-PRE5-AUDIT.md and scripts/stage_42_pre5.py / build_42_pre5.py. Final publication proof records package hashes and source commit. Startup status remains a proposal and is not implemented. Preserve previous release tags and artwork. Private derivative stays outside public Git/release assets.

# Current release checkpoint: 4.2 English / ENAI pre-release 4

Published and remotely verified December 1, 2026: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.2-release-4. Immutable source tag: `98f605334e8721ee95bfcdc1854b3ebe62eaafce`. Main download page updated; all four remote assets match their recorded sizes and SHA256 digests. See `docs/RELEASE-NOTES-4.2-PRE4.md`, `docs/testing/ANDROID42-PRE4-AUDIT.md`, `ANDROID42-PRE4-CLEANUP.json`, and `ANDROID42-PRE4-REMAINING-TEXT.json`. Both editions update matching immutable pre3 bases, retaining game code, DEX, models and audio. Exactly 22 of 236,511 Unity objects and nine display metadata literals change; all 32 protected slots remain intact. Keep prior tags immutable.

All 115 Python tests, three native cache/field/music lifecycle tests (100 transitions), the current 8,760-occurrence display census, both final Portal startups, signing, 16 KB alignment, payload hashes and Defender scans pass. The remaining 17 CJK fields contain creator names or literal chat commands. The display cache is bounded/rooted; the new UI layout hook runs on selection, without a scene scan. Removed two unused thread bindings, excluded the obsolete 4.1 grounding implementation from 4.2 compilation, and replaced private-source build dependencies with repository helpers. No S26 operation for this revision. Public builds contain no diagnostic or private code. Publication proof: `docs/testing/ANDROID42-PRE4-RELEASE-BUILD.json`. The private ENAI derivative was rebuilt separately and remains unpublished and uninstalled.

# Current release checkpoint: 4.2 English / ENAI pre-release 3

Published and remotely verified: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.2-release-3. Immutable source tag: `3194b151c221149a871ce55746cc0a889310130e`. Main download page updated. Artwork-only revision authorized after review. See docs/RELEASE-NOTES-4.2-PRE3.md and docs/testing/ANDROID42-PRE3-AUDIT.md. Three texture records per edition change; all other 236,508 serialized objects and sprite geometry remain identical. Both portal states and both MENU copies are covered. Preserve all prior immutable tags. EN/ENAI retain pre2 runtime, metadata, translations, audio and recognition unchanged. Release assets carry checksums and source tag records.

# Current release checkpoint: 4.2 English / ENAI pre-release 2

Published and verified November 30, 2026: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.2-release-2. Immutable source tag: `3cd2a58908b58319f94f9ad6ddcd7eafd91d4774`. All four remote assets match SHA256/size checks and the main download page points to pre-release 2. Publication records do not move earlier tags.

Read `docs/RELEASE-NOTES-4.2-PRE2.md`, `docs/testing/ANDROID42-PRE2-AUDIT.md`, `ANDROID42-PRE2-RELEASE-BUILD.json`, `ANDROID42-PRE2-COMPONENTS.json` and `ANDROID42-PRE2-REMAINING-TEXT.md`. Blooms active branch is now `4.2`, still commit `9beca3383aa8a2b0c5b22a2dd20d8d7c3f54d0b9`; older main is not the newer translation source. Added 94 display occurrences from 43 safely decoded NewPVZ prefixes, 585 reviewed UI literals, bounded format rules and scoped known-ingredient recipe labels. Four whole-source metadata corrections remove obsolete drawing placeholders/headings. All 32 protected slots and the 245 original failed-component payloads remain intact. The 245 are offline decode failures, not all untranslated fields or missing APK resources; the pre1 audit's explanation is corrected.

Parallel Adventure uses separate typed music hooks. PrepareLoop receives the reviewed replacement clip before native sample-bound calculations. Original/unknown clips pass through; Day/drum frame counts match. Retain active clips across both controllers and check Unity liveness before querying retired sources. No sound-effect redirect or new per-frame reflection is introduced. 4.2 retains its own movement fix; keep the legacy vertical patch disabled.

ENAI uses the verified previous public identity and pinned Android ONNX runtime, with 718 existing plant classes checked against 4.2 enums. New 4.2 classes are not added to the recognition model. Portal Android 13 verifies fresh installations, rendering, reward labels/recipes/Confirm, music routing, native CPU warmup and six reference-image results. Temporary access/reward test saves are restored. Final APK hashes match installed artifacts. 115 Python checks, 564 inherited/current Java fixtures, 848 reviewed/dynamic examples, 1585 native title aliases, the 8766-occurrence census and 16 restoration checks per edition pass. Known Chinese artwork and preserved creator/command fields are listed explicitly; do not claim exhaustive translation/gameplay/device coverage.

# Prior release checkpoint: 4.2 English pre-release 1

Published and verified November 29, 2026: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.2-release-1. Immutable source tag: `24bb341fef7aa65521e118172a2e7198fbafbb2f`. Publication records do not move the tag. All three remote assets match SHA256/size checks, and the main download page points to this release.

EN only. Original Android 4.2 and PC reference hashes, translation pin, safeguards and limitations are in `docs/testing/ANDROID42-PRE1-AUDIT.md`; final artifact proof is in `ANDROID42-PRE1-RELEASE-BUILD.json`. Review source assets contain the pending display fields, new records, dictionary differences, typography guards and complete-source metadata corrections. Do not copy literal indexes or Unity pointers from older releases.

Fixed typed `Core.Lawnf.Before(string,string)` hook, scoped modifier captions, distinct Vanguard tiers, new Ascend headings, English fonts and Close buttons. Original 4.2 grounded velocity is retained; legacy vertical repair disabled. All original game native libraries and original audio are retained. New fusion/zombie prose and modifier values reviewed against current source. 105 Python tests, 552 display fixtures with seven reviewed 4.2 expectations, 1585 native title aliases, 16 actual-APK restore checks and 8766 display occurrences pass. Signature/alignment/hash/Defender checks pass. Emulator installs, starts, renders and refreshes restored 4.1 language files to exact manifest hashes. Physical devices were not tested. Preserve earlier immutable release tags.

# Current release checkpoint: 4.1 pre-release 10

Published and verified November 28, 2026: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.1-release-10. Immutable tag points to `77988b9724df8be0853fd794e445a5e5ca15e512`; publication-record commits do not move it. The two APKs and two proof assets match remote SHA256/size checks. Main README points to prerelease 10. Branch: `agent/translation-4.1-prerelease10`. No APK was installed, and no device or emulator was operated for this revision.

Read `docs/RELEASE-NOTES-4.1-PRE10.md`, `docs/testing/ANDROID41-PRE10-AUDIT.md`, `ANDROID41-PRE10-ALMANAC-COVERAGE.json`, `ANDROID41-PRE10-RELEASE-BUILD.json`, and the three prerelease10 review/provenance/title assets. Blooms pin: ccd24ec9d7d86da4e15967cecbbd7f7b26f6a41d. Scoped complete-record title resolution covers 439 descriptions/883 aliases, including distinct Vanguard tiers and ASCII-colon paragraphs. Temporal Dilation and all four upstream field changes are included; 46 more clear equipment/reward/card messages are translated. All 4297 main Almanac display fields remain English. The wider 5966-field/306-JSON census leaves 14 creator-credit fields only; do not claim every generated mode or screen was translated.

Each public APK derives from its matching public pre9 edition, with six permitted entry changes. Unity bundle/managed Almanacs, DEX, original game native code, audio and recognition remain unchanged. Three guarded metadata display literals change; all 32 protected parser slots remain intact. The current bridges retain vehicle repairs and keep startup experiments disabled. Both ABIs compile; 94 Python checks, 552 Java fixtures, 883 native title cases and 32 actual-APK restoration checks pass. Final APK scans/signature/alignment/compression/entry audits pass. No Android runtime smoke test for this revision; do not overstate host-test coverage. Keep prior release tags immutable.

# Current release checkpoint: 4.1 pre-release 9

Published and verified November 24, 2026: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.1-release-9. Immutable tag points to `6effdd5ffacfb33aecba4e3cc6422d0dd0b864ec`; publication-record commits do not move it. Both APKs and both proof assets match remote SHA256/size checks. Main README points to prerelease 9. Workspace branch: `agent/translation-4.1-prerelease9`.

Read `docs/RELEASE-NOTES-4.1-PRE9.md`, `docs/testing/ANDROID41-PRE9-AUDIT.md`, `ANDROID41-PRE9-ALMANAC-COVERAGE.json`, `ANDROID41-PRE9-RELEASE-BUILD.json` and `assets/prerelease9-4.1-review.json`. Both public editions derive independently from matching immutable public pre8 APKs. Fixed 12 Gods fields by stable IDs, the trident mechanics article and Melon Morph showcase; added 126 reviewed messages, related exact aliases/labels and 17 anchored rules. Generated badges cover 13 tactic groups, including ordinary/maximum and purchased/not-purchased states. Internal group IDs remain unchanged.

Blooms 4.1 ab5d1c03ad44ba2039855381b16045fe54519767 is still current; no newer upstream commit was available. All 4297 display fields in the four named catalogs pass the actual Java translator without CJK. This is not an exhaustive audit of every generated screen/mode. Keep creator names, parsers, logs and internal IDs unchanged.

Each bundle compares 219584 Unity objects with only three reviewed TextAssets changed. Metadata is identical to pre8 and all 32 protected slots remain intact. Each public APK has five permitted entry changes. Native libraries, DEX, audio, ENAI model/lifecycle and the pre8 vehicle correction remain unchanged. 89 Python checks, 502 Java fixtures, 32 actual-APK restoration checks and both final emulator startups passed. Final EN Vanguard tiers and ordinary/maximum badges were checked visibly. The S9 ARM64 candidate startup preceded badge-only dictionary refinements; its exact hash and scope are recorded in build JSON. Final EN was subsequently installed on the tablet, closed. Defender scans passed. Emulator profile restored and emulator stopped. Startup experiments remain disabled.

Public notes omit clean/local/mod/cheats. Private ENAI9 remains outside Git/releases and is installed only on S26 for this revision, without launch. Installed APK hash, accessible save hashes, app ID and first-install identity verified. Exact red3 swipe menu/colors retained apart from revision label; verified pre8 private native payload retained. S9 personal stays pre8. Preserve every existing release tag.

# Current release checkpoint: 4.1 pre-release 8

Published and verified November 24, 2026: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.1-release-8. Immutable tag points to `b793fbcfcfdbaae4fe24fba3161bb84b55174e14`; later publication-record commits do not move it. All four remote asset sizes and SHA256 digests match. The main README points to prerelease 8.

Workspace branch: `agent/translation-4.1-prerelease8`. Both editions derive independently from matching immutable public pre7 APKs. Read `docs/RELEASE-NOTES-4.1-PRE8.md`, `docs/testing/ANDROID41-PRE8-AUDIT.md`, `ANDROID41-PRE8-RELEASE-BUILD.json` and `assets/prerelease8-4.1-review.json`.

Includes the rendered-root vehicle correction from `71aff7f`, extending the earlier pre6/pre7 repair. Review both vehicle follow-up audits for evidence and limits. Blooms 4.1 is pinned to `ab5d1c03ad44ba2039855381b16045fe54519767`: one Almanac field, two showcase tips, nine metadata literals, 21 exact translations and three anchored rules. The 32 protected slots are unchanged. All 219,584 Unity objects were compared in each edition; only three reviewed TextAssets changed. Each APK has eight permitted entry changes; game IL2CPP, DEX, audio and model payloads remain identical.

85 Python checks, 263 Java fixtures, 32 actual-APK restoration checks, both emulator startups and a physical S9 ARM64 EN startup/render/hook smoke passed. Defender scans passed. The emulator profile was restored and emulator stopped. Reporter confirmation, exhaustive combat coverage and 32-bit runtime testing remain outstanding. Startup performance experiments remain disabled.

Public notes omit clean/local/mod/cheats. The personal ENAI derivative stays outside Git and release assets. Its exact red3 Java drawer/colors are preserved apart from the revision label. Installed on S26 and S9 with APK hashes, accessible save hashes and install identity verified; neither personal app was launched. Never move prior release tags.

# Current release checkpoint: 4.1 pre-release 7

Published and verified November 21, 2026 after explicit maintainer publication instructions. Release: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.1-release-7. Source tag points to df5048b6c059e65c3e4e4a919335cad01407f076 and remains unchanged by publication-record commits. All four remote asset sizes and SHA256 digests match. Both editions derive independently from their matching immutable public pre6 APKs. Read `docs/RELEASE-NOTES-4.1-PRE7.md`, `docs/testing/ANDROID41-PRE7-AUDIT.md`, `ANDROID41-PRE7-STATS-AUDIT.json`, `ANDROID41-PRE7-RELEASE-BUILD.json` and `assets/prerelease7-4.1-review.json`. Audited742 plant/238 zombie entries; corrected25 plant/11 zombie descriptions. Blooms4.1 c4872b81c7a846c102a47b54683a3a52e20b652e contributes50 Gods/showcase fields. Retain working Android drawing instructions and reject upstream {0s} currency replacement. Both bundles preserve all gameplay objects; native/Dex/audio/recognition unchanged from pre6. Dynamic Current Stats parser templates remain protected. 85 Python checks,236 Java fixtures,32 actual-APK restoration checks and both emulator startup/restoration checks pass. No physical device operated for this revision. Public notes must not mention clean/local/mod/cheats. Personal build remains outside Git and release assets; exact red3 drawer/colors preserved. Never move previous release tags.

# Current release checkpoint: 4.1 pre-release 6

Published and verified November 20, 2026 after explicit maintainer publication instructions. Release: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.1-release-6. Source tag points to fb2a0af383be44804658044233eae32ef8fd35a8 and remains unchanged by publication-record commits. All four remote asset sizes and SHA256 digests match. Branch `agent/translation-4.1-prerelease6`, clean pre5 base f0f3302. Read `docs/RELEASE-NOTES-4.1-PRE6.md`, `docs/testing/ANDROID41-PRE6-VEHICLE-AUDIT.md`, `ANDROID41-PRE6-VEHICLE-TESTS.json`, `ANDROID41-PRE6-RELEASE-BUILD.json` and `assets/prerelease6-4.1-review.json`. Blooms pin f5f8a205204c71a6a17bcbe250cad8e80eda3c15 has catalog/format changes, no new English wording. Added 509 exact aliases/headings. The zombie descriptions were already English in pre5. Unknown Modifier ID orb 52 was fixed in pre4. Offline AI retains pre4 watchdog/lifecycle fix, with no new model or lifecycle changes. Confirmed stock Zomboni vertical movement instability and duplicate rear damage sprite; scoped metadata-resolved native repairs are included in both public ABIs. Final-runtime Fog combat, roof and physics regression tests pass; physical reporter confirmation remains pending. Public APKs must exclude private cheats and the local diagnostic harness. Only the manifest, dictionary, managed manifest and two bridge native libraries differ from clean pre5. No issues/comments or phones operated. Keep previous release tags immutable.

# Current release checkpoint: 4.1 pre-release 5

Published and verified November 19, 2026 after explicit maintainer publication instructions. Release: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.1-release-5. Source tag points to ca6a561bb5d906189b816b48a1ddbde89d828f42 and remains unchanged by publication-record commits. All four remote asset sizes and SHA256 digests match. Source branch `agent/translation-4.1-prerelease5`, based on public pre4 source 3750bd5. Read `docs/testing/ANDROID41-PRE5-AUDIT.md`, `ANDROID41-PRE5-SCREENSHOTS.json`, `ANDROID41-PRE5-RELEASE-BUILD.json`, `docs/RELEASE-NOTES-4.1-PRE5.md` and `assets/prerelease5-4.1-review.json`. Blooms 4.1 pin `fa5de17a0f6b85f187f74d6ee44c9e6635c38fc5`. All 46 screenshots cover 45 plants already translated in pre4; 42 still contain Chinese in pre3. Do not claim the reporter installed the wrong version or that a loader bug was proved. Existing refresh checks pass. Pre5 adds 221 source-guarded UI/basic-effect literals, 55 usable Blooms updates, 22 complete-match format rules and two composed display corrections. No new plant names or almanac descriptions. Only the version manifest, managed integrity manifest and runtime dictionary differ from each matching clean pre4 APK. Game code, DEX, native libraries, Unity bundle, metadata, music and AI model/lifecycle remain unchanged. The local personal ModDeck derivative is separate, built after the clean ENAI output, and must never be published. Tests are on PC; do not operate phones. Preserve all prior release tags.

# Current release checkpoint: 4.1 pre-release 4

Published and verified November 17, 2026 after explicit maintainer publication instructions. Release: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.1-release-4. Source tag points to bece1a3c71590d64e1db63f85744374191f285d0 and remains unchanged by publication-record commits. All four remote asset sizes and SHA256 digests match. Source branch `agent/translation-4.1-prerelease4`, based on `ec46ec1`. Both normal EN and ENAI are built from their immutable public pre3 APKs; the local private cheat build is excluded. Read `docs/testing/ANDROID41-PRE4-AUDIT.md`, `ANDROID41-PRE4-RELEASE-BUILD.json`, `docs/RELEASE-NOTES-4.1-PRE4.md` and `assets/prerelease4-4.1-review.json`. Blooms 4.1 pin `88f68f1538c108941a4531c138ba0a0c44eacd58` supplies verified new names; preserve Android 4.1 source mechanics where PC prose is stale. Counts: 84 plant and 17 zombie entries, 19 plant and 3 zombie names, 88 gameplay descriptions and 34 flavor fields, plus 28 metadata display literals and five equipment rules. Thirty-two protected metadata slots remain intact. Offline recognition no longer unbinds a healthy ready model merely because a Handler callback was delayed; BIND_IMPORTANT follows the foreground game. Existing critical-memory/game-exit release and bounded failures remain. One display-only fallback covers native-unknown UltiBuff 52 using verified Obsidian Formation text. Zomboni Fog invisibility is not reproduced or confirmed fixed; do not claim otherwise or add speculative rendering changes. Verification is on PC; do not use phones for this release. Prior releases and tags remain unchanged.

# Current release checkpoint: 4.1 pre-release 3

Published and verified November 5, 2026 after the maintainer explicitly requested publication. Release: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.1-release-3. Source tag points to 140e0da85381ce6cdb912d9ff10870362727143f and remains unchanged by publication-record commits. Uploaded asset sizes and GitHub SHA-256 digests match. Both EN and ENAI keep their existing identities and signing key. Runtime setup now runs before restored Unity Activities, only in the game process; the ENAI service process skips Unity setup. Retain the offline model lifecycle policy. Latest Blooms was checked, and unverified new plant names remain Chinese. Device testing ended at the maintainer's request; finish release verification on PC. Read `docs/testing/ANDROID41-PRE3-RELEASE-BUILD.json`, `docs/testing/ANDROID41-FEEDBACK2.md` and `docs/RELEASE-NOTES-4.1-PRE3.md`. Earlier checkpoints below are historical. Do not move prior release tags.

# Current release checkpoint: 4.1 pre-release 2

Published and verified on November 4, 2026 after explicit maintainer authorization. Release: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.1-release-2. The public prerelease has both final APKs, checksums and the source build manifest; all uploaded sizes and GitHub SHA-256 digests match. Homepage README commit 19a27a5d89530da1c22b8311c31cd6209a96ce11. Source tag points to 38090bc8a4dce9e06e9d676c364bf75ef7fbf331 and is not moved by later publication-record commits. Simple notes and README contain no em dashes. Source branch `agent/translation-4.1-prerelease2`, based on `a362a3c`. Read `docs/RELEASE-NOTES-4.1-PRE2.md` and `docs/testing/ANDROID41-PRE2-RELEASE-BUILD.json`. Standard r7 and ENAIlocal4 are promoted byte-for-byte unchanged under public pre-release2 filenames. Do not rebuild or change the retained recognizer lifecycle. Keep the two app identities and save directories separate. No further phone testing is needed for this publication. Earlier local-only instructions below are historical and are superseded by this authorization for the two recorded APKs. No additional device access or external chat messaging is authorized or needed.

# Current local checkpoint: camera explanation and uniform UI-position captions

November 4, 2026. Branch `agent/translation-4.1-ui-layout`, based on `3e51b38`. Read `docs/testing/ANDROID41-UI-LAYOUT.md` and its BUILD record first. ENr7 (4100109), SHA256 `7e372f8d95f8e044741cdc9ecb1c2c2231814ddb769c5770a40de6d65f6351ed`, is `outputs/PvZ-Fusion-4.1-English-feedback3.apk`; ENAIlocal4 (4100110), SHA256 `5df589bfc7f152a74b615dbc0d07ca7a176a42c172bdceb077c8c0fb9865b2d8`, is `outputs/PvZ-Fusion-4.1-English-ENAI-local4.apk` in this continuation chat. Both installed on USB S26 after explicit user approval to restart the paused round. No push/tag/release.

Thirteen UIConfigMenu captions now use fixed24 instead of independent18..72 auto-sizing. Exact tree and219,584object audit proves only those13caption font fields changed. No text/RectTransform/input/setting/native/Java/music/model change. Live EN screen is uniform, readable and unclipped; leave it open for user review. ENAI shares the audited payload and unchanged runtime; not separately opened in this follow-up. All8EN+2ENAI saved JSON hashes match pre-update backups. No Retroid touched.

Official4.0.5 and4.1 both default to cameraSize5 and canvasMatch1, with the same5/6/7 zoom cycle. Earlier S26 backup had6; actual latest live comparison started at7. Default Screen mode at2340x1080:5fills field height,6/7show more empty black world margins. Restored initial live7; all8EN JSON hashes identical after restoration. Do not silently change the user's saved zoom or install an automatic camera override. Recommend Settings > Camera Zoom >5 for a larger field. Lower dated checkpoints remain historical; retained-session ENAI policy from local3 is unchanged.

# Current local checkpoint: 4.1 EN r6 and retained-session ENAI local3

November 4, 2026. Branch `agent/translation-4.1-enai-local`, based on `f670f5a`. Read `docs/testing/ANDROID41-ENAI-LOCAL.md`, `ANDROID41-ENAI-LOCAL-BUILD.json` and the updated feedback audit/build record first. The older checkpoints below retain historical states. Public pre-release 1 is unchanged. No push, tag, release or external message is authorized for these new candidates.

Current outputs are in the continuation chat's `outputs/`: regular `PvZ-Fusion-4.1-English-feedback2.apk` (4100106, r6), SHA256 `fb219ee164ac1fe9a39c44900ed3b29814e4ec36b39c80b01788f4ce4af31ddc`; optional `PvZ-Fusion-4.1-English-ENAI-local3.apk` (4100108), SHA256 `21d3f1b66bab5b97e456a161584787bce285dc584ba4458a0b79230735e6e406`. Both installed in place on authorized USB S26 R5GL14CN45N. Eight EN and two ENAI JSON backups remain byte-identical after updates/live checks. Do not uninstall, clear data, seed saves or touch the Nova/Pocket S. All taps require game focus; save copies and evidence stay local.

Shared changes include the protected stat parser correction, faithful 1498/5008 prose, English Plant Info headings and mixed drawing-tool footer coverage. Live S26 Plantern/Peashooter stats and 5008 description pass. EN recognition remains original online behavior; busy maps to429/503. Both Original and Blooms music load expected tracks, with inactive references retired; no speculative music change. The remaining report has no reproducible symptom and may refer to the Original soundtrack option.

ENAI keeps its old package/certificate and ORT1.24.3/model. Reused direct input/tensor, primitive stable ranking, allocation-free BFS neighbors and disabled idle spin reduce avoidable work. The 4.1 endpoint is a loopback ROOT because Begin appends /recognize. Service configuration removes upstream credentials. Actual Android six-fixture recognition and an in-game candidate/award pass. The user explicitly requested keeping the model loaded: final local3 removes routine idle, background and mode-exit unloads. It retains the first-use session until actual activity finish, critical memory pressure or Android reclaim. Failure recovery remains. Never reintroduce routine unloads without discussing that preference.

75 Python tests,71 display fixtures,172 exact preprocessing/ranking checks,33 async recovery/lifecycle checks and4metadata+12almanac restore fixtures pass. Both ABI/package/signature/alignment checks pass. EN r6 native loadable sections match r5 except GNU build IDs. Detailed retained-session RAM/idle/mode/background results are in the current audit and local `work/s26-20261104/`. Long-session leak-free operation and every-device music smoothness are not proven.

# Current local work: first Android 4.1 tester feedback

November 4, 2026. Branch `agent/translation-4.1-feedback1`, based on publication checkpoint `2f46155`. Local r5 (`4100104`, `4.1-English-pre1-r5`) is built and signed, not installed, pushed or published. APK SHA-256 `954599b6ad3b1db22a52102350971b1d0ea55c27355e023cd0f8feb1a7794a98`. Candidate path is the continuation chat's `outputs/PvZ-Fusion-4.1-English-feedback1.apk`.

Read `docs/testing/ANDROID41-FEEDBACK1.md`, its BUILD record, and `assets/feedback-4.1-review.json`. The real stat-card defect was caused by translating the intermediate GetPlantInfo templates before BuildModernStats split on LF and U+FF1A. Fifteen templates are now protected, fourteen active literals restored, and final labels translated by the existing display hook. One scoped Damage Bonus collision fix; no new hooks/scans. Two source-guarded plant records receive faithful prose with unverified names retained. Drawing hint/footer translated. Official recognition code/configuration and music are unchanged; busy maps to HTTP 429 or 503, not a demonstrated client slowdown.

75 Python tests, 64 display fixtures, 17,136 released-engine parity inputs, .NET parser regressions, both ABI builds, package/signature/alignment checks and actual signed-APK save/override restore checks pass. Exactly two serialized objects and eight non-signature APK entries differ from r4. No phone access or live service requests. Device testing and any next publication require the maintainer's next instruction. Local evidence and build inputs are in the continuation chat's `work/feedback41/`; reuse its candidate and build records, not an old pre-r4 payload.

# Current release checkpoint: Android 4.1 pre-release 1

Published and verified on November 3, 2026 after explicit maintainer approval. The final tested r4 APK was uploaded unchanged as `v4.1-release-1`; the public asset size and SHA-256 match. The homepage README points to this release. See `docs/testing/ANDROID41-PRE1-RELEASE-BUILD.json` for the publication record. Source branch: `agent/translation-4.1`. APK SHA-256: `27ed3d62353c43c585400efee8d0808c83deb52403ca858709400cbfb44abea3`. One EN APK; no offline AI variant. Read `docs/RELEASE-NOTES-4.1-PRE1.md`, `docs/testing/ANDROID41-PRE1-BUILD.json` and `docs/testing/ANDROID41-PRE1-AUDIT.md`. Older checkpoints below describe historical states. No additional device access is needed for publication.

# Publication checkpoint: Android 4.0.5 prerelease 3

Published and verified on 2026-10-21 after explicit maintainer approval. The prior local-only restriction is revoked. The existing prerelease3.apk was published unchanged, SHA256 9d10eb7b8082ac27b9530a526f9cffb7dcfc0a1e27011e2951054a6a70810b5c, as v4.0.5-release-3. Release URL: https://github.com/silvershadowkat/pvzf-android-translation/releases/tag/v4.0.5-release-3. Source tag points to 00b402717072a0fc574deabc71fa14def07cb3fa. Release notes are docs/RELEASE-NOTES-4.0.5-PRE3.md. All three uploaded asset hashes were verified. Default Player renaming was investigated only and is not included. User will initially share the public link privately with mods. No Discord posting authorized.

Earlier checkpoints below describe historical local-only states. Consult the release build record for completed publication status.

# Maintainer handoff for Claude and other coding agents

## Latest checkpoint: local prerelease 3 r20 (2026-10-21)

Local prerelease 3 r20: 232 exact display translations and nine formatted rules; all four English diary pages and corrected PVZ Fusion Fans credits; narrow Magic Plantbrush unavailable-message fallback. All earlier prerelease 3 runtime, music, projectile UI and managed-refresh work retained.

Both ABI builds, signature/alignment/package/native integrity, eight managed-refresh checks preserving 11 fixtures, 624 regex checks, 17 base display checks and 1,203 expanded translation fixtures passed. Artwork comparison: exactly two of 208,662 serialized objects changed. Final APK payload hashes match audited inputs.

r20 installed in place on S26 (R5GL14CN45N). Runtime initialized; all nine readable nontranslation files, including both survival saves and player/garden data, remained unchanged through installation and startup. Existing managed overrides match the APK. Feature/UI smoke checks and private settings verification still need user testing. Check Magic Plantbrush notification/fading/navigation, diary page placement and credits, editor text fit and an existing survival save. Residual CJK includes aliases, internal identifiers, diagnostics and unverified terms. No claim of exhaustive live-screen coverage.

User explicitly requested a local build only. Nothing published, pushed, tagged or committed. Installable filename: `PvZ-Fusion-4.0.5-English-Android-prerelease3.apk`. Version code 4050339; SHA256 `9d10eb7b8082ac27b9530a526f9cffb7dcfc0a1e27011e2951054a6a70810b5c`. Internal test1-r20 is byte-identical. Latest installed S26 build is r20; feature checks remain pending. Do not uninstall EN, clear data, reseed or touch the Retroid.

Active source workspace: `C:\Users\plim\Documents\Codex\Projects\Plants-Vs-Zombies-Fusion\source\pvzf-android-translation`; branch `agent/translation-4.0.5-prerelease3`, base `68dec6e20c84588ef12eb17d6a7e72286278085e`. Working changes are uncommitted. Detailed evidence: `C:\Users\plim\Documents\Codex\2026-09-06\https-github-com-silvershadowkat-pvzf-android\work\upgrade405\pre3\final-audit-r20` and sibling `art-r20`, `package-test1-r20`, `magic-plantbrush-audit`.

Read docs/testing/ANDROID405-PRE3-FINAL-AUDIT.md first, then earlier review/coverage/guide/editor/save-test notes as needed. PC overlay remains c7fb5997d65e1d5248f3d7a9ca9c9e0a4b516640. The runtime base has its older separately recorded pin.

Layer order: previous r19 payload, apply_parchments_405.py, translate_final_ui_405.py, build_runtime_apk.py variant test1 revision 20. Keep reviewed source assets and manifests from source-review.zip. Do not rerun old preparation steps over newer layers. Original game native libraries remain unchanged. The native unavailable-button hook is in runtime/english.cpp. AI recognition is parked and excluded.

The save-refresh policy has not changed. r19 previously retained all nine readable files, including both survival slots; user confirmed save loadability. This does not substitute for r20 testing. Preserve shared ADB and unrelated jobs. All task build/helper sessions finished; final process audit stored in the local output folder.

## Earlier checkpoint history

## Current local 4.0.5 prerelease 3 work (2026-10-21)

Latest test result: user confirmed r11 Tactic Modifiers no longer crashes, no Chinese noticed in Gods Almanac checks, and Projectile Info looks good. On S26, both real survival files (`level40.json`, `Player/Saves/level40_9999.json`) plus player/garden data remained byte-identical after staging two known stale language overrides, reinstalling r11 in place and starting the app. All nine non-fixture readable files were unchanged; both language overrides exactly matched current APK payloads after refresh. Local backup retained, no save writes/restores. See docs/testing/ANDROID405-PRE3-SAVE-TEST.md. Latest phone PID 19793; ask user to load a survival save for the separate loadability check. Deferred next translation audit: Recommended Levels > Super Level Editor > top-right Chinese button/window, with a close control incorrectly labeled Disabled. Do not claim that batch is fixed. No task-owned helpers/builds remain; no publication.


Branch `agent/translation-4.0.5-prerelease3`, uncommitted local work, no publication. Latest main candidate is test1-r11 (4050321), installed over main-r10 on S26 at explicit user request. playerData.json SHA remained identical across installation. PID 15533 reached the visible main-menu changelog and logged one playing Blooms source. User reported a Tactics crash; two existing identical native stacks were collected without relaunching. The shared field setter passed an address-of-pointer for managed references. Revision 11 uses il2cpp_field_set_value_object for TMP/legacy text and UnityEvent references, plus a compile-time pointer guard for value writes. Native ABI regression tests passed, including the expected negative compilation. Both Android ABI builds and signing/alignment/ZIP/translation/managed-refresh checks passed. Only the two added runtime libraries and manifest/revision entries differ from r10. See docs/testing/ANDROID405-PRE3-RUNTIME-FIX.md and audit-r11-delta.json.

User also confirmed Projectile Info toggles correctly on r10 but appears during plant selection, overlaps Open Almanac, jumps into the left stack after starting, and has an oversized label. Revision 11 follows the health button's active state, uses the native grid without manual placement, and insets a smaller two-line label. No original gameplay button is replaced. Crowded modes remain unverified; the original grid has one column, not automatic wrapping. Do not silently claim all screen sizes or modes are covered. The phone was left untouched during diagnosis. The user then said "install when ready"; r11 was installed with -r and launched once. The user subsequently confirmed Tactics no longer crashes and the Projectile Info button looks good; crowded-mode/aspect-ratio checks remain broader validation items.

User requested release-note credits: ClarkStacks for the T-key Projectile Info button, S.O.R.O.B for music choice, and testers collectively for easier save-preserving translation updates. Draft notes updated with these credits and the one-time RH-to-EN transfer caveat. Manual seed-to-main-r9 updating already corrected both stale labels and preserved progress/settings/music. r10 clean startup also passed per user. Never uninstall, clear data or reinstall the seed on this S26. Remaining validation includes r11 crash/UI fixes, gameplay music/drums, real multiple-profile/mode saves and other aspect ratios. Runtime extension, EN identity, managed refresh and integrated controls are authorized; historical data-only restrictions do not apply.

Package is `com.LanPiaoPiao.PlantsVsZombiesEN`, separate from prerelease 2 RH. No automatic cross-package save import. Future EN updates retain Android app data and refresh only known metadata overrides and explicitly managed runtime files. For fresh fixture testing only, install the lower-version refresh-seed APK first, create test progress/settings, then install test1 over it without uninstalling. This test has already passed on the current S26; do not reseed it. The Gods Almanac caption changes from STALE TEST Coins to God Coins. Never publish the seed.

Outputs: `C:/Users/plim/Documents/Codex/Projects/Plants-Vs-Zombies-Fusion/releases/4.0.5-English/prerelease-3`. Build evidence: task workspace `work/upgrade405/pre3`. PC pin remains `94b9ec0aecc3cea494c5b2c2883a7cbf14642440`. Dobby source pin `21f07a5ce184cda9346afb8009c07fe7e47390d0`. Only `Dobby-android` is used; earlier experimental Dobby folders in the task workspace are not build inputs. Both original game native libraries remain byte-identical; the added runtime hooks eight feature methods and two IL2CPP initialization exports. Device testing and publication approval remain pending. Do not claim complete Chinese coverage or validated runtime stability from host tests.


## Published 4.0.5 prerelease 2

Branch `agent/translation-4.0.5-prerelease2`. The maintainer approved local test 3 unchanged, published as `v4.0.5-release-2`; tests 1 and 2 are superseded. Read `docs/testing/ANDROID405-PRE2-RELEASE-BUILD.json` for the verified public asset and source commit. Read `docs/testing/ANDROID405-PRE2.md` and its audit/build records. It adds 140 reviewed JSON display edits and 16 metadata changes relative to prerelease 1. Test 2 was installed fresh on the S26 Ultra; its three screenshots confirmed known group/condition leftovers and a missed ordinal suffix. Test 3 translates all four trial availability conditions and removes that suffix, using `assets/prerelease2-screenshot-labels-4.0.5.json` after the test 2 manifest. PC uses visible-text runtime hooks, but no dedicated tactic-group handler or bare-group mapping was found in the pinned translator. Group identifiers remain protected. The previous claim that PC lacked most tactic text was incomplete: those records exist in `travel_buffs.json` and need full-record projection into split Android fields. Only the exact `descriptionOverride` path is newly display-editable; all runtime fields remain guarded. Two plant duplicate-ID exceptions have explicit bilingual identity reviews. Four bare PC name conflicts remain held. Prerelease 1 is preserved. Publication and uploaded digest verification are complete. Test 3 has no additional device test; do not imply otherwise. Collect team feedback.

## Published 4.0.5 prerelease 1

Branch `agent/translation-4.0.5-prerelease1`, release tag `v4.0.5-release-1`. The maintainer approved the existing local test 1 APK unchanged after an S26 Ultra smoke test: generally smooth, no obvious issues, Gods Almanac/tactics still substantially untranslated. Read `docs/testing/ANDROID405-PRE1.md` and the RELEASE-BUILD record. Preserve the exact artifact hash and signature when handling publication. The latest reviewed PC pin is `94b9ec0aecc3cea494c5b2c2883a7cbf14642440`. Current-source factual corrections, UI and music manifests use the 4.0.5 suffix. Do not reuse old metadata/object IDs wholesale or translate internal keys. Smoke testing is not exhaustive device validation.

## Historical 4.0 development


The active Android-only follow-up branch is `agent/translation-4.0-prerelease3`, based on metadata-safety commit `d997b2fc0e27d720ae75f56feb835b6f0edf45eb`. Local prerelease 3 test 1 is prepared but not published or device-tested. Read `docs/testing/ANDROID40-PRE3.md` and its build, validation and upstream records. It contains 11 display edits and the previous four internal metadata restorations. The latest reviewed PC 4.0 commit is `e6f597488b4756d1cc43ff223198feae24df64ae`. Apply `assets/prerelease3-display-4.0.json` with `scripts/apply_reviewed_display_patch.py` after the metadata-safety step. The user said the prior diagnostic seemed better but was unsure; do not claim a confirmed stability fix. Preserve internal Chinese keys even when PC English exists. The entire tactic area still lacks usable PC wording; two plant descriptions have conflicting PC IDs; puzzle labels also identify resources. See the screenshot dispositions before attempting more translations.

The preceding branch `agent/translation-4.0-prerelease2` fixes a confirmed prerelease 1 catalog-string regression; its approved rev 3 artifact is published unchanged as `v4.0-release-2`. Read `docs/testing/ANDROID40-PRE2.md` for that repair.
The maintainer verified test1 catalog operation and Nugget-shroom. The published prerelease 2 uses **local rev 3** unchanged, with the public filename omitting `-rev3`. Apply rev 2's `assets/gods-almanac-ui-4.0.json` after the protected-catalog repair, then rev 3's `assets/gods-almanac-rev3-4.0.json` with `scripts/apply_gods_almanac_ui.py`. Rev 3 uses explicitly approved provisional **God Coins**, generic level labels and five reviewed effect descriptions. Read `docs/testing/ANDROID40-PRE2-REV3.md`. Preserve all type/group/ID fields and unknown terminology. Exact PC English replaces these fallbacks when valid. The maintainer explicitly approved rev 3 as-is for publication. Do not imply exhaustive device testing. See `docs/testing/ANDROID40-PRE2-RELEASE-BUILD.json` and `docs/RELEASE-NOTES-4.0-PRE2.md`.
Read `docs/testing/ANDROID40-PRE1.md` and `ANDROID40-PRE1-BUILD.json` in that directory before using the historical 3.9 pipeline below. Release `v4.0-release-1` publishes the maintainer-approved revision 2 APK unchanged. Its three allowed payloads include resources.resource for 17 reviewed PC music replacements. PC archives are references only; do not build a PC release. Future releases still require user authorization. Provisional context-aware AI UI rules, navigation overrides, source pins, known PC conflicts, and upgrade guards are documented in the 4.0 handoff.

This file is the fastest way to resume the PvZ Fusion Android English port.
Read it completely, then read `README.md`, `docs/RESEARCH.md`, and
`docs/WORKFLOW.md` before changing build logic.

## Historical 3.9 objective and result

The repository contains reproducible tooling for porting the PC English
translation of *Plants vs. Zombies: Fusion* to the Android IL2CPP build. The
current supported target is Android 3.9.

The release is not a decompiled/recompiled Android application. It preserves
the Android shell and replaces exactly two Unity/IL2CPP data files:

- `assets/bin/Data/data.unity3d`
- `assets/bin/Data/Managed/Metadata/global-metadata.dat`

Do not commit APKs, extracted game data, translated bundles, metadata, DLLs,
font assets, or signing keys. `.gitignore` intentionally excludes them.

## What was learned

Joseph Franci's 3.6.1 English APK and aha's unfinished 3.8.1 APK use the same
fundamental method: translate IL2CPP literals in `global-metadata.dat`, modify
serialized Unity text/UI and fonts in `data.unity3d`, then repackage/sign.

Metadata replacement alone is insufficient. Almanac databases, TMP labels,
font references, baked textures, and layout live in the Unity bundle.

The clean 3.9 pipeline combines:

1. Teyliu PC branch `3.9` pinned to a recorded commit;
2. conservative mappings from English Android 3.8.1 Update 6, restricted to
   official source strings that are unchanged in 3.9;
3. same-version serialized UI translation;
4. TextMesh Pro font and SDF atlas transplantation;
5. narrow Android-specific layout fixes;
6. version-gated legacy textures followed by current PC textures;
7. post-build validation and comparative APK safety auditing.

See `docs/RESEARCH.md` for the full evidence and object-level discoveries.

## Known local inputs for the clean 3.9 rebuild

These files are deliberately absent from Git. A maintainer must supply legally
obtained copies under the ignored local directories.

| Purpose | Expected local path | SHA-256 |
|---|---|---|
| Official Chinese 3.9 APK shell/reference | `artifacts/ChineseAPK3.9.apk` | `a3adf7d8742d537f167217867e943e1b9faeaa361a868e33e388a373671320b0` |
| Known-good English 3.8.1 baseline | `artifacts/PvZ-Fusion-3.8.1-English-Android-update6.apk` | `a8441c6792363e0475ad0d989ce2046ec6d536f3011ef9496dc8e1eaf6a35c93` |
| Official Chinese 3.8.1 comparison | `artifacts/ChineseAPK3.8.1.apk` | `1d6789a388621f544ea1c29778acfb12645933b67153ecaed4f54a48c7fa43c0` |
| PC English data | `translation-data/PVZF-Translation` branch `3.9` | `d150f6f0d5ea16622c4e0b5ee6ce798d60e9c5d1` |

Never silently accept a hash mismatch. Upstream downloads are sometimes
replaced without changing their filename.

## Environment

- Python 3 with `requirements.txt`
- Unity version: `2022.3.62f1`
- Android SDK Build Tools 35.0.0 (`aapt2`, `zipalign`, `apksigner`)
- Dummy DLLs generated for the matching IL2CPP build, locally under
  `il2cpp/eng381_embedded/DummyDll`
- current PC translation checkout/data under ignored local directories

On Windows:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Historical 3.9 build order

The important rule is to begin each major stage from its documented clean
input. Do not repeatedly mutate an already-generated asset unless the stage is
explicitly designed as a final polish pass.

1. Build translated metadata with `scripts/build_metadata_translation.py`.
2. Build translated TextAssets with `scripts/build_unity_text_translation.py`.
3. Apply serialized UI translations with `scripts/build_unity_ui_translation.py`.
4. Transplant fonts using `scripts/replace_unity_font_data.py` and
   `scripts/transplant_tmp_font_asset.py`.
5. Refine Almanac typography with `scripts/refine_almanac_layout.py`.
6. Apply Android-specific finishing work with `scripts/polish_android_ui.py`,
   passing the official 3.8.1 source bundle so old Android fallbacks cannot
   translate genuinely new 3.9 source text.
7. Apply version-gated Update 6 textures with
   `scripts/apply_legacy_texture_translations.py`.
8. Apply validated current PC texture translations with
   `scripts/apply_pc_texture_translations.py`.
9. Apply the exact `LETS ROCK` UI fix and final em-dash normalization.
10. Run `scripts/audit_remaining_cjk.py` and review every *visible* result.
11. Package only the two payloads with `scripts/package_apk_payload.py`.
12. Align, release-sign, and verify the APK.
13. Run `scripts/audit_apk_release.py` against official Android 3.9.

Every builder writes a JSON report and reopens/revalidates its generated file.
Treat a failed validation as a real failure; do not delete checks to get a
build through.

## Historical 3.8.1 final-polish specifics

The following section records the Update 6 baseline mechanics. It is historical
context, not the complete 3.9 stage order above. Important details:

- Almanac PC `<size>` tags are removed because Android applies a different
  effective scale.
- the three plant-detail skin selectors use the compact label `Skin`;
- the rotating Almanac footer is width-limited so it does not cross Search;
- duplicate live Help/Hotkeys overlays are blanked because the parchment
  already contains that content;
- the Help parchment is Texture2D path ID `2199`, named `thanks`, and must
  remain exactly 1400×600;
- the complete credit line `Joseph Franci · aha · SilverShadow · Codex` is
  baked into that texture using embedded Font path ID `6493` (`fzjz`);
- live TMP component path ID `179902` is deliberately blanked after baking;
- the disclaimer is rewritten to avoid the awkward phrase “only on the dev.”

Path IDs are valid for this exact 3.8.1 bundle only. For a future version,
locate objects semantically and confirm ownership/hierarchy before porting the
numbers. Do not assume an unchanged path ID points to the same object.

## Typography traps

The game contains multiple superficially similar TMP assets. Do not use any of
them for the parchment credit - the final renderer uses the embedded legacy
`fzjz` Font data directly and bakes pixels into the texture:

- `Dynamic` (path `178475`, material `1`) – transplanted readable UI face;
- `fzjz Dynamic` (path `178476`, material `112`) – compact/bold face that made
  the added credits look wrong;
- `汉仪夏日体W SDF` (path `178477`, material `2`) – parchment handwriting.

Changing only the Font object is not enough for TMP. The character/glyph
tables, atlas texture, material, source Font pointer, and fallbacks must agree.
Always reopen the bundle and validate the pointers after saving.

## Translation policy

Translate only confirmed player-facing text. Remaining CJK counts include
creator names, level-maker identifiers, internal keys, shader documentation,
and raw legacy data. Blind replacement can break lookups or game logic.

For each newly seen Chinese string:

1. capture the screen and navigation path;
2. identify whether it comes from IL2CPP metadata, a TextAsset, TMP `m_text`,
   or a baked texture;
3. prefer the current PC translation when an exact semantic match exists;
4. add the narrowest deterministic transformation;
5. validate the rebuilt file and retest that screen.

## Historical release safety and signing

`scripts/audit_apk_release.py` proves that the manifest, DEX, native `.so`
libraries, resources, and all other non-signature entries are byte-identical
to the official Chinese APK shell. Only the two declared data payloads may
differ. This is strong comparative evidence, not an absolute malware guarantee.

The public Android/AOSP test key must not be used for a community release:
anyone has its private key and could publish a malicious accepted update.
Joseph used a private personal key; aha used the public Android test key. This
project uses a dedicated private release key stored only in ignored local
files. Preserve secure backups and publish only its certificate fingerprint.

The package remains `com.LanPiaoPiao.PlantsVsZombiesRH`. Consequently, a build
signed by a different certificate cannot install over Chinese, Joseph, or aha
builds. Users must back up saves, uninstall the old app, then install this one.
All future releases signed with the same project key can update in place.

## Minimum device test matrix

- fresh install and first launch;
- relaunch and save persistence;
- main menu and changelog/disclaimer;
- Adventure, Challenge, Puzzle, Survival, and Odyssey entry;
- plant, zombie, mechanic, and modifier Almanacs;
- long plant/zombie descriptions and scrolling;
- skin selector arrows and label;
- Help/Credits parchment at 16:9 and a narrower/wider Android display;
- plant selection, storage, Zen Garden, Settings, and language menu;
- both `arm64-v8a` and `armeabi-v7a` if devices are available.

## Future-version strategy

For a new Android release, first inventory and diff the clean new Chinese APK
against 3.8.1. Rebuild metadata from current PC dictionaries, then port Unity
changes by semantic object name/type. Use historical Android builds only as
translation/layout references, never as structural bases for another version.

If the game changes Unity or IL2CPP versions, regenerate matching dummy DLLs
and confirm TypeTree support before editing anything. Keep each version's
inputs, generated reports, and object mapping separate.

## Definition of done

A release is done only when:

- all builders and reopen validations pass;
- serialized visible UI has no unexplained CJK;
- the APK comparative audit passes;
- ZIP integrity, zip alignment, and v1/v2/v3 signatures verify;
- malware scanning reports no detection (record scanner/date, without claiming
  that one scanner is conclusive);
- the final APK hash and signing certificate fingerprint are published;
- at least one real-device smoke test passes;
- the source commit/tag exactly corresponding to the APK is pushed.
