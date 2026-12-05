# 3.0.1 calibrated English fonts and launcher badge

Prepared December 5, 2026. Final Portal-verified pre4 is
`bd70dccf2efd4d511247f5e30f7cb1a014b3a974d04d1ad490f840a068c1370a`.
The font-only measurements below describe the intermediate candidate; the
targeted card/Settings follow-up and device checks are documented afterward.

The 4.2 pre6 Dynamic font supplies PvZ2 Regular, its 703-character SDF table,
atlas and embedded font data. The old 3.0.1 Dynamic, fzcq, fzjz and line roles
are calibrated separately to their original capital heights. Line heights,
ascent/descent, baseline and tab advances retain their original physical
metrics. Nonzero extra spacing is compensated for each role's scale.
Font size, auto-size bounds, wrapping, overflow and text rectangles are not
changed. Existing PvZ2 and numeric roles remain intact.

Twelve direct handwriting-font references use an unused Latin font slot with
equivalent vertical metrics. The original CJK font remains intact as fallback.
All six English roles share one atlas and only the canonical Dynamic asset
can add glyphs. Static aliases fall back to it. This avoids duplicate atlas
allocation and competing glyph packers. Materials retain their existing
shader, colors and outline settings with matching atlas/SDF parameters.
No runtime hook, scene scan, polling or extra atlas is introduced. Existing
unused atlas objects are retained rather than deleting potentially referenced
assets.

## Verification and limits

- Reopened all 157,110 Unity objects. Exactly 27 reviewed font, material,
  atlas or text-reference/spacing objects change from the formula-only base.
  The formula catalog and all other objects remain byte-identical.
- Independently checked 2,633 TMP components for unchanged serialized text,
  font sizes, auto-size limits, wrapping, overflow and margins.
- Measured 1,757 real single-line ASCII captions using glyph advances at
  matched capital height. None is wider than its original caption.
- Validated font/material pointers, fallback graph and one dynamic atlas writer.
- These are offline checks, not a claim that every rendered screen fits.
  Lowercase proportions, glyph ink, runtime-generated strings, legacy UI.Text,
  rich-text layout and long-text pagination need real rendering on Portal.
- Six transparent launcher PNG resources retain their original sizes, from
  36 to 192 pixels. The existing flower artwork has a small bottom-right
  `3.0.1` badge. No app label or package identity changes.
- APK ZIP integrity, v1/v2/v3 signing, release certificate and 16 KB alignment
  pass. Exactly the Unity bundle and six launcher PNGs differ from the
  formula-only pre4. Native code, DEX, dictionary, metadata, manifest and
  Blooms music remain unchanged.

Combined candidate SHA256:
`d883af140413fda2b922e4835047ef36329c8e3d342a2a9342d32cba9971e5af`.
This supersedes the local formula-only candidate for future device checks.
Compact evidence is in `3.0.1-mobile-fonts/`.

## Portal follow-up: card labels and actual fit

The live check found that related cards had blank captions and several Settings
captions extended past their buttons. `build_almanac_card_layout.py` changes
only 241 display/link objects. It fits the two Settings captions and their
shadows within 112 by 36 logical rectangles. It connects and fits 78 existing
Almanac caption slots. Card captions use bounded auto-sizing and wrapping;
the description text and recipe catalog remain unchanged.

`runtime301/almanac_card_labels.inc` hooks only `AlmanacCard.Start`. It calls
the original initialization first, then obtains the English name from the
stock cached `Lawnf.GetName` catalog lookup. Cards with no caption clone the
standard Almanac caption once during initialization. No scene scan, retained
scene object, per-frame callback or gameplay CardUI change is introduced.
Unknown names retain the original caption. All fields and methods resolve
through IL2CPP metadata instead of fixed memory offsets.

Portal checks cover named basic/fusion grids, related cards, longer two-line
names, restored Cherryshooter formula and description page turning, Plants
and Zombies headings, Settings, Help, Mechanics, modifiers, Odyssey entry and
plant selection. Normal selection cards retain their Sun costs. Android app
info renders the 3.0.1 icon badge. An original-save relaunch confirms normal
unlock gating. Both sessions have no checked managed-call/fatal/exception
errors. Original save bytes and power settings were restored; app closed.

The public layout builder and both native ABI builds reproduce the exact
installed payload hashes. Only the bundle and the two translation-plugin
libraries differ from the intermediate font/icon candidate. Original
libil2cpp/game libraries, DEX, metadata, dictionary, manifest, music and icon
resources remain unchanged at this follow-up stage. ARMv7 was not run on a
device. This is representative UI coverage, not an exhaustive playthrough.

## Reproduction

Use the matching 3.0.1 dummy DLLs and Python environment with UnityPy/Pillow.
Start from the formula-only pre4 bundle documented in
`ANDROID301-FUSION-FORMULAS.md`. Extract the donor bundle from immutable 4.2
pre6. Supply paths explicitly; never infer object IDs across other versions.

1. Run `build_mobile_fonts.py` with `--base-bundle`, `--donor-bundle`,
   `--dummy-dlls`, `--output WORK/mobile-fonts.unity3d` and
   `--report WORK/font-bundle-audit.json`.
2. Run `audit_mobile_font_fit.py` with the same `--base-bundle`,
   `--modified-bundle WORK/mobile-fonts.unity3d`, `--dummy-dlls` and
   `--report WORK/font-fit-audit.json`.
3. Run `prepare_version_icons.py --source
   assets/artwork-3.0.1/icon/icon-3.0.1-badged.png --work WORK`.
4. Run `package_mobile_style.py --base FORMULA_PRE4.apk --work WORK
   --sdk SDK --jdk JDK --secret PRIVATE_SIGNING_DIRECTORY`.
5. Run `build_almanac_card_layout.py --base-bundle FONT_BUNDLE
   --dummy-dlls DUMMY_DLLS --work WORK`, then `build_runtime.py` with diagnostics
   OFF. Stage its two stripped plugins as `WORK/libpvzfenglish-ABI.so` and
   `runtime-build.json` as `WORK/card-runtime-build.json`.
6. Run `package_mobile_style.py --card-labels --base FONT_PRE4.apk --work WORK
   --sdk SDK --jdk JDK --secret PRIVATE_SIGNING_DIRECTORY`.

The helpers fail if their pinned base, role expectations, object audit,
caption comparisons or packaging checks do not match. Extracted game data,
font files, APKs and signing material stay outside Git.
