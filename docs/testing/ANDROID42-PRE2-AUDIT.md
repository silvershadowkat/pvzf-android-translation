# Android 4.2 English pre-release 2 verification

Prepared for pre-release 2. Artifact checks and device evidence are recorded in the release build record; publication adds the immutable source commit and remote asset digests.

## Translation coverage

The current Blooms `4.2` branch resolves to `9beca3383aa8a2b0c5b22a2dd20d8d7c3f54d0b9`, also used by pre-release 1. A fresh check found no additional translation commit. The older `main` branch must not replace this catalog.

The additional source reviews cover 94 display occurrences in 43 Parallel Adventure assets and 585 metadata UI literals. These include opening dialogue, plant and zombie descriptions, reward choices, shops, equipment, counters and editor controls. Existing plant names and current Chinese mechanics supply the terminology; gameplay component tails and enum identifiers are not rewritten.

The reward screen exposed a gap between literal templates and their formatted output. Bounded full-string rules now handle the reviewed current templates. Captured Chinese arguments must themselves have reviewed exact translations. Recipe translation is limited to known ingredients inside three NewPVZ display components; existing Almanac discovery explanations retain their behavior. Unknown formulas pass through.

The staged dictionary has 19,715 exact entries and 854 regular expressions. Verification passes 848 reviewed and concrete formatted examples, 564 inherited/current display fixtures, 115 Python checks, and the existing broad display census. The broad census retains 18 occurrences containing original creator identities or command examples. This census does not prove that every reachable game screen or baked image is English.

Four further whole-source metadata corrections remove obsolete Magic Plantbrush instructions/status notices and use the established Super Stacking heading. The original and pre-release 1 metadata hashes, complete source strings and previous replacements are required before applying them. All other literal bytes and all 32 protected slots are verified. These corrections do not change Unity gameplay records.

## The 245 component decode failures

These are offline decoder failures, not a count of untranslated labels. Classifying their headers gives:

| Component | Count |
| --- | ---: |
| Global ZombieDataAsset | 175 |
| NewPVZ.PlantDataAsset | 29 |
| NewPVZ.ZombieDataAsset | 11 |
| NewPVZ.PlotDataAsset | 3 |
| NewPVZ.ZombieEntity | 11 |
| NewPVZ.BulletEntity | 6 |
| NewPVZ.RollingNutEntity | 1 |
| UnityEngine.Tilemaps.Tile | 4 |
| Unresolved built-in references | 2 |
| HoverGardenConfig | 1 |
| SimpleFileBrowser.FileBrowser | 1 |
| UniversalRenderPipelineGlobalSettings | 1 |

All 245 raw component payloads compare byte-identical between official 4.2 and the English bundle. Only six failures cite missing built-in-resource dependencies in the offline audit workspace. The APK includes `unity default resources`, unchanged from the original (SHA256 `a9a74ab363888de3ea14ef01e780f851a395d4c6f5d5bcebad74a2a3e4785d16`). The bounded reader recovers the display prefixes from the 43 NewPVZ data assets without parsing or modifying unsupported managed-reference tails. It also verifies full consumption of the three dialogue assets.

## Parallel Adventure music

The new mode uses NewPVZ.AudioManager rather than GameAPP.PlayMusic. Version-gated hooks register its two exact music sources and select reviewed remixes at PrepareLoop. Passing the selected clip into that method preserves sample bounds based on the selected clip's frequency and length. Its native scheduling, synchronization, volume, pause and fade methods remain in control.

Current MainMenu, SelectCard, Day/Day_drum and UltimateBattle assets match existing replacements. Day and its drum replacement have identical frame counts and sample rates. MainMenu's one-second start offset and the other assets' zero offsets are retained. Original selection passes official Parallel Adventure clips through. The unmatched `loon` cue and future unknown cues remain official. No sound-effect source is added to the redirect list. Cache retirement retains both controllers' active clips and releases the Parallel sources on StopMusic.

The production-hook host harness checks classic roof preloads, reuse, fallback, 100 transitions, sound-effect isolation, the new controller's profile selection/start offset, cross-controller retention and shutdown. Portal logs confirm the new controller hooks, Blooms MainMenu and Day/drum resource selection. Original selection persists across restart and bypasses the Parallel redirect. A stale classic source lookup exposed during the scene transition was corrected with Unity object-liveness checks. This is routing and startup evidence, not an exhaustive listening or loop-duration study for every cue.

## ENAI and remaining checks

ENAI retains the verified 718-class recognizer catalog. Its IDs and existing names match 4.2; the 20 new plant IDs do not have recognition classes and are not advertised as supported recognition targets. Six golden matcher fixtures pass. The desktop ONNX native runtime fails DLL initialization in two JDK environments; that desktop library is not packaged in Android. On Portal, Android native CPU warmup succeeds, all six reference-image requests return the expected acceptance/plant IDs, and the real drawing window returns English candidates and awards a selected plant. Positive requests took approximately 128-173 ms in that run; this is not a performance guarantee for other devices.

Fresh EN and ENAI installations and title rendering succeed on Odin 2 Portal, Android 13. The reported black graphics were not reproduced. That does not establish compatibility with the unknown reporter's device or installer error. All further device work used Portal after the user stopped phone testing. Temporary test saves were used to reach otherwise locked recognition/reward screens; their pre-test files are restored afterward. The reward screen visibly renders the heading, both fusion formulas and Confirm 2/2 in English. Its original choice wording is retained at the user's request.

The baked Parallel Adventure portal artwork and original creator names retain their original lettering. Other specialized-mode labels can retain upstream translation-status notices; the display census is not a claim that every mode is fully translated. APK signatures, 16 KB ZIP and ELF alignment, original native-library/resource comparisons, actual-APK restoration checks and final Defender scans are recorded separately. Installation/startup checks do not establish exhaustive gameplay or compatibility with every Android device.
