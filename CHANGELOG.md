# Changelog

All notable changes to Managed Democracy Meal Act are recorded here. The format follows Keep a Changelog; the project uses semantic versioning.

## [1.0.0] - 2026-12-29

### Added

- First public release for RimWorld 1.7, built and tested against the installed **1.7.5041 rev1065** baseline.
- Bilingual Chinese/English “Managed Democracy” proclamation in `About/About.xml`, separated by a gold rule.
- Original, non-official icon and **1024 × 1024 (1:1)** preview artwork with a gold-corner **1.7** badge and the bilingual focused message “奢侈食物和精致食物不再浪费营养 / Lavish meals and fine meals no longer waste nutrition.”
- In-game recipe/item descriptions and raw-food filter summaries in English, Simplified Chinese, Traditional Chinese, French, German and Russian.
- Research notes, baseline snapshot, Chinese and English live-test reports, six full-window inspection screenshots, source manifest, deterministic packaging and validation tools.

### Changed

- Fine meals (plain, vegetarian, meat-only) now use **0.5 nutrition** total (plain accepts any allowed raw food; variants keep their filters), produce **0.9 nutrition**, and cost **600 WorkToMake** = 2 × simple meal.
- Lavish meals (plain, vegetarian, meat-only) now use **0.5 nutrition** total, produce **0.9 nutrition** instead of 1.0, and cost **900 WorkToMake** = 3 × simple meal.
- All six x4 bulk recipes now use **2.0 nutrition** total, produce **3.6 nutrition**, and cost **2400** (fine) or **3600** (lavish) work, i.e. exact per-meal equivalents of the single recipes.
- Cooking descriptions no longer claim that deliberate waste is needed for a better meal.

### Unchanged

- Simple meal values, all non-target food, market values, taste/mood effects, feeding offsets, rot behavior and Cooking skill requirements (none / 6 / 8).
- No Harmony dependency, no C# runtime patches, no replacements outside the targeted definitions.

### Verified

- Chinese full live flow: **190 PASS / 0 FAIL**. English full live flow: **190 PASS / 0 FAIL**.
- Seven real cooking bills completed for the simple control and all six target meals: each consumed exactly 10 units of a 0.05-nutrition raw food and yielded exactly one 0.9-nutrition meal.
