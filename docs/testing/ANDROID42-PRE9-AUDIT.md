# Android 4.2 pre-release 9 artwork audit

Cherry Bomb's ExplosionPowie translation was skipped during the 4.2 migration because two standalone Texture2D records shared the same name. Pre6 and pre8 EN and ENAI retained original Chinese lettering. The CherryBombAtlas contained a third baked copy.

Restored the previously reviewed POWIE!! image from 4.1 English pre10 in both standalone textures and the atlas region. Expanded only the direct particle sprite's tight Chinese mesh into a four-vertex quad, retaining pivot, canvas, pixels per unit and texture pointer. The atlas sprite was already a full quad and remains unchanged.

Per edition, all 236,511 serialized objects are compared after reopening. Exactly four change: resources.assets textures 2736, 2837 and 4391, and sprite 18075. All other objects, pointers and atlas mapping remain identical. Only ASTC 6x6 blocks covering the 200x200 label and its four-pixel gutter are re-encoded; the rest of the atlas bytes are retained. All 18 neighboring atlas sprite regions remain pixel-identical. Standalone texture formats, dimensions and mip counts are retained. Both extracted sprite renderings show the complete English lettering.

The signed APK comparison permits exactly AndroidManifest.xml and assets/bin/Data/data.unity3d to change from the pinned matching pre8 edition. Every other entry, including original game libraries, translation runtime, DEX, metadata, dictionaries, fonts, music and AI models, is byte-identical. ZIP entries are streamed and CRC-checked; compression methods are preserved. Both builds pass release-certificate verification, v1/v2/v3 signatures and 16 KB alignment.

144 Python regression tests pass. The final EN APK was installed on AYN Odin 2 Portal and a real Cherry Bomb explosion was captured showing POWIE!! without clipping. Final ENAI installation and startup graphics pass. Captured logs have no fatal, SIGSEGV or null-reference matches. ARMv7 packaging is retained but no ARMv7 device test was available. Accessible original Portal saves, install identities and stay-awake settings are restored and verified. No S26 operation.

No runtime code, reflection, hooks, caches, textures, atlas dimensions or texture memory were added. The changed direct particle mesh uses fewer vertices. This revision does not refresh other translations or gameplay. See ANDROID42-PRE9-VERIFICATION.json for exact per-edition hashes and comparative records.

Malware check: portable ClamAV 1.5.5, signed main/daily/bytecode definitions updated December 2, 2026, 3,628,219 signatures. Both APKs scanned, 5.28 GiB examined, zero infected files, exit code 0. File/scan size limits cover both archives and exceeding them is configured as an alert. Defender CLI and AMSI attempts stalled without output and were terminated; no Defender pass is claimed. A scanner result is supporting evidence, not an absolute safety guarantee.
