# 4.2 pre-release 3 artwork audit

This release derives from each matching published pre-release 2 APK. Only AndroidManifest.xml and assets/bin/Data/data.unity3d change. All DEX, native libraries, translated metadata, recognition models, audio and other ZIP entries remain byte-identical to pre-release 2. Existing signatures and 16 KB alignment are retained and reverified.

For each edition, all 236,511 serialized objects were hashed before and after rebuilding. Exactly three Texture2D records change: resources.assets 662 (portal atlas, both label states), 1171 and 3209 (pause/options backgrounds). Dimensions, texture formats and mip counts remain unchanged. All sprite geometry/UVs, materials and other objects are identical. Imported image alpha and pixels outside the bounded label regions are preserved; the two ASTC textures are recompressed in their original format. No gameplay, save or reward-wording changes are included.

Both final APKs pass signature, ZIP alignment, duplicate-entry, compression and per-entry comparison checks. Microsoft Defender reports no threats in either final APK. EN and ENAI upgrade installs and startup/render checks were performed on the AYN Odin 2 Portal (Android 13); screenshots verify English lettering and transparent edges. No S26 gameplay testing is included.

## Before and after

Portal before:

![Original portal sign](remaining-chinese/portal-sign.png)

Portal after:

![English portal sign](artwork-4.2-pre3/portal-after.png)

Pause heading before:

![Original pause heading](remaining-chinese/pause-heading.png)

Menu heading after:

![English MENU heading](artwork-4.2-pre3/menu-after.png)

The 18 creator/chat-command fields listed in ANDROID42-PRE2-REMAINING-TEXT.json remain intentional. The two confirmed artwork labels in that older inventory are now addressed. This is not exhaustive OCR of all unvisited modes.
