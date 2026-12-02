# PvZ Fusion 4.2 English / ENAI - pre-release 6

- Expanded Odyssey translations for assembled card panels, equipment effects, consumables, rewards, investments and notices.
- Fixed active-slot and overflow labels, plus descriptions that became Chinese when combined with other text.
- Corrected eight stat and effect templates, including two that incorrectly displayed an undiscovered-plant message.
- Removed the outdated Untranslated annotation from Odyssey Evolved.
- Removed superseded metadata text blocks, reducing the metadata file by about 2.2 MB while preserving its other active sections.

The audit traced 1,621 methods across 234 classes, including shared interface/save helpers, and checked 1,586 referenced literals plus 5,208 text compositions. Validation includes 3,274 display regressions, 115 Python tests and eight managed refresh checks. Final card locations and equipment stat text were also checked on AYN Odin 2 Portal.

Gameplay logic, compiled runtime, Unity data, artwork, audio and recognition models remain unchanged from pre-release 5. Install over your matching EN or ENAI app without uninstalling; back up saves first.

Creator names, actual command examples and retained legacy image lettering remain as documented in the audit. Offline AI retains its verified 718-class catalog; the 20 new 4.2 plants do not yet have recognition classes. Blooms 4.2 has no newer translation update.
