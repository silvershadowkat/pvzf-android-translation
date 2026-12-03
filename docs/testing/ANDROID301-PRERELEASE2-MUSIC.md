# Android 3.0.1 pre-release 2: Blooms music

This is an audio-only update over immutable English pre1 (`79afb481a1b474859483bb72d47bad10c079124dfe90afb42840dfaa9ce47c56`). The user requested Blooms music by default, with no toggle. Translation, artwork, game code, native runtime, DEX, metadata, package identity and the Abyss 17/27 repair stay byte-identical in the APK.

Sixteen matching tracks come from exact-version Blooms `3.0.1_android_v2`, commit `dd998bbd5ed82323afdbc2144aeed4d27f3e68d9`. `Battle` has no matching 3.0.1 AudioClip/resource path, so it is not assigned speculatively. `loon` is rhythm-game timing content and keeps its original soundtrack, following the established Android mapping. Snow/boss/victory tracks without replacements remain original.

The stock GameAPP/SoundManager/PreludeMusic disassembly uses the actual clip length, and the native code remains unchanged. Day/Pool/Fog/Roof drum stems have equal decoded frame counts. Night's drum arrangement is intentionally independent: the stock controller starts/stops it, so it is not padded or trimmed. The short silent Roof prelude is retained as supplied.

Music uses constant loudness gain only, -18 LUFS target and -2 dB true-peak ceiling, common gain per base/drum pair. No tempo changes, dynamic compression, polling, new music hooks or toggle are added. Unity's Android FSB Vorbis encoder is used with the established quality 80 setting. FSB sample counts match decoded PCM frames. Clips use native decompressed playback with background loading and no preload.

The external resource is compacted rather than retaining unreachable old song banks. Every nonreplacement audio payload is verified byte for byte. Only AudioClip records change in the Unity bundle; most changes are updated resource offsets. All non-audio serialized objects remain hash-identical, including all translation/layout fixes. Four APK entries change: bundle, external resource, manifest version, and music credits in NOTICE. All remaining entries and compression methods are identical.

Build using `scripts/legacy301/build_blooms_music.py` with `--base`, `--blooms-archive`, `--ffmpeg`, `--encoder`, `--work`; then `package_blooms_music.py` with `--base`, `--work`, `--sdk`, `--jdk`, `--secret`. Use isolated scratch space; do not commit audio intermediates or signing material. Final signing, ZIP integrity, original package/label and 16 KB alignment checks pass. Portal playback verification is recorded separately.

## Portal verification

The installed final APK hash matches `134a3b6adf028901eb4e6581dcf06f6abd7817bf5516010378ffdd6ebc27949c`. Actual lossless device output matches the Blooms menu, card-selection, day and night sources. The original-menu control is distinguishable from the new menu soundtrack. The day check was repeated with in-game SFX muted to separate music from gameplay sounds. Original save bytes and power settings were restored and the app was left closed. Abyss 17 still shows both active Ghost Glooms. No runtime/audio errors appeared. Full song playthroughs and every stage were not tested.

The stale-cache guard was exercised with matching data and deliberately wrong same-size bytes; wrong data is rejected. See `3.0.1-pre2/music-audit.json` and `portal-audio-verification.json`.
