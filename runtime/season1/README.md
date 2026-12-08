# Original Abyss Season 1 host

The frozen game payload is the English 3.0.1-30 pre-release 4 APK, SHA-256 `bd70dccf2efd4d511247f5e30f7cb1a014b3a974d04d1ad490f840a068c1370a`. The bridge originated at this repository's `v3.0.1-release-4` tag, commit `b30773ef77ebd98c6106f2ced131f3fc93991411`. It retains the scoped ghost fix and old almanac card labels.

`season1_host.inc` adds a separate persistent-data root, old-book-only unlock preview, original Adventure-45 entrance prerequisite and menu handoff. It does not patch old IL2CPP methods, plant statistics, recipes, stage rules or save serialization. The original Unity library receives only verified read-only asset-path substitutions. Original data and game libraries are compared entry by entry during packaging.

Java isolation lives in `runtime/java/com/silvershadow/pvzf/legacy`. Only this module is loaded in `:abyss_season1`; modern Unity exits before it starts. The old dictionary, preferences, databases, files and native persistentDataPath have distinct owners. No automatic profile import occurs.

Build standard EN/ENAI with `scripts/build_42_pre11.py`. To include this module, explicitly pass `--with-season1 --season1-apk <pinned-original-apk>`. Standard is the default and does not need the old APK. Both bridges use the pinned Dobby archive through `scripts/dobby_safety.py`, which initializes ARM execution state and word-aligns ARM code allocation. `runtime/tests/ArmTrampolineTest.cpp` covers poisoned construction, prior Thumb-sized allocation, call-through and restoration. `Season1PreviewScopeTest.cpp` covers nested, threaded and exceptional preview scopes. QA diagnostics are off in public packages.
