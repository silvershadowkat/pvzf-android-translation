# Android 4.2 pre10 I, Zombie audit

Reviewed all 92 current Chinese CustomIZ tips fields, including five chapters, tutorials, B-side stages, hints and credits. Current Blooms 4.2 commit: 9c563b845773ba4d3c0e4f64ef4fb0a05ab623a7. 89 fields match source-aligned English mappings; three current-source differences were reviewed individually (4-9 formatting, 1-9B wording/layout and updated credits). Creator names retain their original spelling.

The review preserves all semantic words, numbers and hidden-hint alpha controls. It removes obsolete invisible padding, reflows the calculation example and applies explicit line heights so dense instructions fit the existing bottom panel. Twenty-six anchored composed-footer rules translate chapter/tutorial titles while preserving difficulty values and internal resource keys.

Each edition compares all 236,511 serialized objects against pinned pre9: exactly 92 TextAssets change, exclusively tips fields. Internal names and every gameplay field remain identical. Only four non-signature APK entries change: manifest, bundle, translation dictionary and translation manifest. Public runtime code, native libraries, DEX, metadata, fonts, audio and recognition assets are byte-identical to pre9. No runtime polling or hooks were added.

Validation: 147 Python tests, 6,944 real Java display fixtures and eight managed-refresh checks preserving eleven save/settings/unknown fixtures pass. Final signed APKs pass signature and 16 KB alignment checks. ClamAV 1.5.5 with signed current definitions reports both public APKs OK and zero detections.

Portal checks use the actual final packages: EN long 4-6 Tutorial, updated credits and 1-9B layouts, plus ENAI startup. Stages were opened for inspection, not played one by one. An EN save-write permission warning came from the shell-injected test fixture; it was resolved by making the shell-created fixture writable, and the final EN recheck has no exception. All accessible original test-device saves and settings are restored after checks. Chinese creator credits are intentional; stage instructions and composed footers are English.
