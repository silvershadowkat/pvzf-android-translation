Restores missing plant fusion recipes and improves English readability in the 3.0.1 Almanac.

- Restores all 339 fusion formulas and 20 conversion formulas present in the original 3.0.1 catalog. Preserves ingredient order, quantities, base notes, upgrade alternatives and special operators. The 105 entries with no original recipe remain unchanged.
- Adds plant names to the Almanac's main grid and related fusion cards, using the existing catalog names. Names fit inside the cards; normal gameplay cards retain their Sun costs.
- Uses the PvZ2 Regular face from our 4.2 build, calibrated to preserve the existing capital heights and vertical spacing. Fits the two Settings captions that extended beyond their buttons during device testing.
- Adds a small 3.0.1 badge to the original flower icon so this edition is easier to distinguish.
- Preserves Blooms music by default, the Abyss 17/27 Ghost Gloom repair, prior translations and gameplay data.

Checked on the AYN Odin 2 Portal: installation and final APK hash, startup and relaunch, plant and zombie headings, recipe visibility, description page turning, main and related card names, longer names, Settings, Help, Mechanics, modifiers and Odyssey plant selection. No managed-call, fatal or checked exception errors appeared in the test logs. The original save and power settings were restored.

Offline checks cover all 464 catalog entries, 359 recipes, 2,633 TMP components and 1,757 caption-width samples. The final layout follow-up changes only 241 reviewed display/link objects; the recipe catalog remains unchanged. Both native plugin ABIs compile, and source builds reproduce the packaged bundle and plugin bytes. ZIP integrity, v1/v2/v3 signatures and 16 KB alignment pass. This is a focused regression test, not a complete playthrough. ARM64 was tested on device; ARMv7 was built and audited offline.

Updates package `com.LanPiaoPiao.PlantsVsZombies30`, retaining launcher label `PlantsVsZombiesRH`. It installs separately from the main 4.2 English edition. Previous releases are unchanged.

APK SHA256: `bd70dccf2efd4d511247f5e30f7cb1a014b3a974d04d1ad490f840a068c1370a`
