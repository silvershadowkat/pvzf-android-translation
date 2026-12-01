# Android 4.2 English / ENAI — pre-release 4 audit

Public pre-release 4 uses the existing EN/ENAI application identities and signing certificate, with version codes 4200107 and 4200108. It derives from each matching immutable public pre3 APK. Earlier tags remain unchanged.

## Almanac and Help corrections

- Classic Plants/Zombies titles use the banner width and stay on one line.
- Search placeholders are baked English labels; editable user input remains untouched. Gods search placeholders are included.
- The bottom tip has its own space beside Search, bounded automatic sizing, and one-line wrapping. Five compiled rotating tips no longer impose legacy size overrides or a forced second line.
- Gods Almanac exit says Close. The renderer matches the actual `GameLevel.RogueShooting.AlmanacShootingMenu.exitButton`; settings toggles retain Disabled.
- Parallel Almanac unlock states and counts are English. Basic Plants is translated only in its live status field, preserving the shared category key. The zombie count uses a complete English format string.
- English ability descriptions have more vertical room. The recipe follows below them, while the related-fusion action sits beside Abilities. The original detail method rewrites that action's Y position, so a scoped post-layout hook reapplies its position after selection.
- Toggle Zombie HP drops the W/R suffix; key bindings are unchanged.
- Help keeps the original parchment and handwriting style. Updated credit roles and the current 3/4/P/V hotkeys are on the parchment. Two duplicate live text components are disabled; their source text is retained. The return hint sits below the parchment rather than over its last credit line. Creator names and acknowledgements remain intact.
- Portal-family records were checked against current 4.2 source. Astro-nut introductory prose and Synchronizer Snipea's malformed availability/recipe/modifier labels were cleaned up. Established names, ability numbers, and behavior remain unchanged. The community term “alt portal” was not a precise asset identifier.

## Portal verification

Test device: AYN Odin 2 Portal, Android 13, serial ee7e5a5c, dedicated ADB server port 5039. No S26 UI or installation was used.

Confirmed: English search and typed search results; single-line classic titles; Gods Close and English placeholders; clean Help parchment; shorter HP toggle; Parallel Basic Plants/Unlocked status; Cherryshooter and the longer Pea-storm Commando ability prose with clear recipe materials and order note. Related-fusion action placement was checked after live selection.

The apparent missing Parallel menu was a mistaken reading of its baked artwork and short synthetic taps. Held taps open its Almanac normally; no entry repair was added. A temporary diagnostic build and a built-in PassAll fixture were used to inspect all 29 plant entries. Neither diagnostics nor the fixture belongs in deliverables. The initial preparation pass restored the published pre3 apps and original saves. Final pre4 verification updates both Portal apps in place, restores the same three original save files, removes its test fixture, and restores the original stay-awake setting. Installed APK hashes and retained package identities are verified.

## Build integrity

Both editions change exactly 22 of 236,511 Unity objects. The other 236,489 are byte-identical to matching pre3 sources. Nine complete metadata display literals change: three unlock labels, five rotating tips, and the zombie count. Format arguments and all 32 present protected metadata slots are verified. The dictionary has three reviewed corrections.

Each public APK changes only its manifest, bundle, metadata, dictionary, managed manifest, LawnStrings refresh, and the two translation libraries. Game code, models, other DEX files, and all other entries remain identical; ZIP compression methods are preserved. Signing and 16 KB ZIP alignment pass. All four native translation libraries have 16 KB LOAD alignment and contain no diagnostic or private MOD code. Managed payload hashes are checked against their actual APK entries. The full 115-test Python suite passed. Final public startup/UI sessions had no fatal or null-reference errors. The shared Help layout and Gods Close button were checked in the final EN build. Final ENAI covers startup and the Parallel Almanac.

## Runtime and build cleanup

Removed the unused `il2cpp_thread_attach` and `il2cpp_thread_detach` bindings left from an earlier startup design. The already-disabled 4.1 grounding implementation is now excluded entirely from 4.2 compilation. Original 4.2 movement remains in control.

Reviewed object lifetimes: class/method/field caches hold stable IL2CPP metadata; display and music objects use rooted GC handles, released on eviction or retirement. Recognizer pending references cancel when their menu closes. The new Almanac layout hook runs after selection and retains no scene pointer. No new frame loop, scene scan, or polling task was added.

The project bridge compiles without warnings under the selected unused/uninitialized/return/null-dereference checks in both ABIs and editions. The only warning is an unused static helper in the unchanged Dobby dependency. The bridges are slightly smaller than the prepared candidates; no large size or speed improvement is claimed.

The public build script now uses repository helpers, with no dependency on private derivative source. Staging writes only modified catalog refresh files and streams large-file hashes instead of reading another full bundle into memory.

All 115 Python tests pass. Native tests cover bounded display-cache eviction and handle release, field-write ABI behavior, and 100 music transitions. A fresh scan of the current payload checked 8,760 display occurrences: its 17 CJK-containing fields are 16 creator/contributor fields and one literal chat-command example field. See `ANDROID42-PRE4-REMAINING-TEXT.json` and `ANDROID42-PRE4-CLEANUP.json`.

## Fonts, map, and remaining Chinese

Classic plant descriptions use the existing Hanyi handwriting font; modifier cards use the existing Dynamic game font. Those body fonts remain unchanged. The bottom tip alone uses the game font for readability.

Parallel Adventure retains the original two-axis DragView, allowing access to tall branches. No map or progression behavior changes.

The reported Chinese labels are addressed in this release. Chinese creator names and acknowledgements intentionally remain in the Help artwork. This is not a guarantee that every progression-dependent screen in the entire game has been visited.
