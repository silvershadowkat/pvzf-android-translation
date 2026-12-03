# PvZ Fusion 4.2 English / ENAI pre-release 8

This update validates the live Plant Info stat display and makes its labels clearer.

- Checked every plant configuration through the original game stat formatter on AYN Odin 2 Portal: 782 configurations, covering all 762 Almanac plants and 20 internal entries, with 2,346 normal, modified and zero-value cases.
- Verified plant names, stat labels, numerical values, decimal intervals, negative speed bonuses and hidden zero-value rows. Audited equipment, ingredient and sync text as well.
- Clarified Plant Info labels, including Production Interval, Attack Speed Bonus, Attribute Countdown and Light Level. Other menus keep their existing terminology.
- Translated the two Sandbox Sun-entry prompts while preserving typed values and the game's input handling.
- Kept the game's live calculations and stat-parser templates intact. Icicle-shroom remains correctly described with its current 4.2 base interval of 1.5 seconds; the older 2.25-second value belonged to 4.1.

The exhaustive checks use isolated controlled field objects through the game's original formatter and production translation path. They do not spawn every plant in combat or certify every upgrade, initialization effect or equipment combination. Representative final UI checks complement the per-configuration results.

Both editions retain pre7's catalog and modifier corrections. Original gameplay code, Unity data, artwork, audio, saves and Offline AI assets are preserved. Diagnostic code is excluded from the downloads.

Install over your matching EN or ENAI edition without uninstalling. Back up saves first.
