# Legacy Android 3.0.1 workflow

This tooling is intentionally separate from the 4.2 pipeline. Run from this worktree with `PVZF301_WORK` set to an external `work/upgrade301` directory. Never run the archived Blooms plugin DLL. Only its JSON and PNG resources are inputs.

Inputs and tools:

- Original `OtherVersion_3.0.1.apk` and comparison `OtherVersion_2.8.2.apk` under the project artifacts/original-chinese directory. Their SHA256 values are pinned in the verification notes and packager.
- Blooms `3.0.1_android_v2`, commit `dd998bbd5ed82323afdbc2144aeed4d27f3e68d9`, extracted as `blooms301/PvZ_Fusion_Translator`.
- Immutable public 4.2 pre5 APK in the project releases directory, used only as a canonical translation/naming source.
- Python with UnityPy and Pillow; Java/Android SDK/NDK/CMake; Dobby source; Il2CppDumper. Set `PVZF301_JAVA_HOME`, `ANDROID_HOME`, `PVZF301_DOBBY_SOURCE`, `PVZF301_IL2CPP_DUMPER_DIR` and `PVZF301_INSPECT_TOOLS` as needed.
- `PVZF301_SECRETS` points to local signing material. Secrets, extracted assets, dictionaries and APKs stay outside Git.

Ordered production steps:

1. Run `inspect_sources.py`, then `inventory.py` to extract and inventory pinned originals. Investigation scripts are read-only and optional.
2. Run `prepare_dictionary.py`, `complete_dictionary.py`, `metadata_translations.py`, `trim_dictionary.py`, `extend_runtime_inputs.py`, `normalize_typography.py --dictionary-only`, `render_census.py`, and `audit_font_sources.py`. The census executes the actual Java translator and numeric regression fixtures.
3. Run `bake_bundle.py`, `bake_credits.py`, `fix_context_labels.py`, `refresh_almanacs.py`, `fit_buttons.py`, `fit_menu_labels.py`, `restore_body_layout.py`, `fit_mechanics.py`, then `bake_reviewed_art.py`. Reviewed English PNGs and their region manifest are committed under assets/artwork-3.0.1. Preserve body paragraph wrapping/pagination.
4. To reproduce the reviewed image formatting from imagegen outputs, set `PVZF301_GENERATED_IMAGES` and run `prepare_art.ps1`; the outputs are audited by `audit_prepared_art.py`. The exact English lettering, constraints and source provenance are recorded with the artwork. This formatting step is optional when using committed reviewed PNGs.
5. Run `final_bundle_audit.py`, `build_runtime.py` without diagnostics, `verify_native_apis.py`, then `package_local.py`. The packager rejects stale source/binary/dictionary/bundle audit combinations, verifies signatures/alignment/identity, and compares original native libraries and metadata byte for byte.
6. Verify final APK bytes on the AYN Odin 2 Portal only, resolving its serial from a local baseline file and confirming the model before use. Never reset shared ADB servers. Use disposable package-30 saves, check Abyss 17/27 and layout/menus, collect logs, then restore the initial save and power settings. Device-specific scripts and serials are intentionally untracked.
7. Publish the final APK, checksums and build report on a dedicated 3.0.1 pre-release tag. Keep 4.2 branches, tags and latest-download links untouched.

The diagnostic build is private investigation tooling, not a release artifact. No runtime scene scan or per-frame hook is added. See `../../docs/testing/ANDROID301-PRERELEASE1.md` for scope and limitations.

The archived English plant descriptions omit original recipe sections. After
the English catalog is generated, run `restore_fusion_formulas.py` before
`bake_bundle.py` or `refresh_almanacs.py`. Supply the matching original
`LawnStrings.txt`, generated English catalog and packaged dictionary. The pass
restores 339 fusion recipes and 20 conversion recipes by source plant ID,
preserves ingredient order, quantities and base/upgrade notes, and leaves 105
entries with no source recipe untouched. It rejects unknown ingredient tokens
and is idempotent. Never translate full recipe strings through the display
dictionary because some recipe-shaped keys contain challenge/unlock messages.

For a catalog-only update over immutable pre3, use `build_formula_bundle.py`,
`audit_formula_catalog.py`, then `package_formula_fix.py`. These preserve all other Unity objects and APK
entries except the required manifest version marker. See
`../../docs/testing/ANDROID301-FUSION-FORMULAS.md`. Portal layout testing is
still required before publishing the prepared pre4 candidate.

The final pre4 font/icon and card-name steps are documented in
`../../docs/testing/ANDROID301-MOBILE-FONTS.md`. Apply calibrated fonts before
the narrow `build_almanac_card_layout.py` follow-up, build the runtime with
diagnostics OFF, then use `package_mobile_style.py --card-labels` over the
pinned font/icon candidate. Card names come from the stock catalog lookup on
AlmanacCard initialization, without changing gameplay card costs or unlocks.



For the music-only pre2 update, see `../../docs/testing/ANDROID301-PRERELEASE2-MUSIC.md`. It starts from the retained immutable pre1 APK and archived Blooms ZIP; the full translation pipeline does not need to be rerun.

For the composed-display correction after pre2, run `fix_composed_displays.py`
after dictionary preparation and typography normalization, then run both
`render_census.py` and `audit_composed_displays.py`. The latter checks assembled
first/repeat-clear reward panels, LF/CRLF variants, live stat lines, color
arguments, named final hits, Odyssey completion, and unknown-input pass-through.
The original census alone did not cover the assembled result screen.

`package_display_fix.py` accepts explicit base, dictionary, work, SDK, JDK and
secret directories. It pins the immutable pre2 APK and permits exactly two
changed entries: the dictionary and the version marker. No native, DEX, music,
gameplay data or artwork rebuild is needed. Candidate builds remain local until
publication is requested. See `../../docs/testing/ANDROID301-COMPOSED-DISPLAYS.md`.
