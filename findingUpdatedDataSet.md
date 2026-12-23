# Updated data set (final.db): effect on Jonas's results, and what to do if we switch

Status 2026-12-23: the team switched (Roger's branch is merged in `main`). Jonas's four notebooks (`backbone_checks`, `diets`,
`meat_companions`, `meat_replacements`) were re-run in place on branch `jonas_dataset_update` and match the check run in
`data.nosynch/_update_check/` cell by cell (only DataFrame row-index labels differ in `diets` cells 11 and 12). Changed in
the working tree, not committed: the four notebooks (outputs and typed findings tables), the result CSVs listed in step 4,
`FINDINGS.md` (Backbone checks, Dietary profiles, Meat companions and replacements) and the comment in `structure.tex`
line 28. `meat_replacements` has one new code cell (4.2) that computes "tofu alone" and "legume without tofu", which were
typed text before. Report text of Jonas's sections needs no number change. Open for others: `dataset.tex` (Lucien).
The sections below are the original analysis and plan from 2026-12-21.

## What changed in the data

Only `recipes.pkl` (metadata). `ingredients.pkl`, `ingredient_info.pkl`, `ingredient_graph.gml` and the embeddings have the
same SHA-256 as before, so the full network, the backbone, the communities and the centralities are identical.

- `site_country`: 50,763 recipes newly assigned (cookpad.com split by country; elwasfa.com and supermama.me -> EG).
  Recipes without a country: 64,839 -> 14,076. The missing value is the empty string `""`, not NaN.
- `site_region`: 39,724 cookpad recipes moved from "Global" to their region (Southeast Asia 38,839 -> 73,353).
- `detected_language`: set for every recipe (was missing for 441,445 = 47%). New column `language`.
- Countries with >= 500 recipes: 68 -> 69; with >= 2,000: 50 -> 51 (Thailand is new). Japan's share is unchanged (15.0%).
- `download_data.py` also downloaded `final.db` (3.4 GB, git-ignored), because `RAW_FILES` only lists `recipes.db`.

## How this was checked

Only notebooks written by Jonas that read `site_country`, `site_region`, `detected_language`, `load_recipes` or the
country thresholds. Each was re-run top to bottom on a copy outside the repo (`nbconvert --execute`) and its outputs
were compared cell by cell with the committed outputs. Seeds are fixed. Library code (`library/replacements.py`,
`cooccurrence.py`, ...) was last changed in the same commit as the last notebook run (07a88cd), so the differences come
from the data. There was no control run on the old data.

| Notebook | Uses the changed fields? | Result |
|---|---|---|
| `backbone_checks` | yes, country-stratified backbone (cells 14-18) | numbers drift, conclusion holds |
| `diets` | yes, country shares (cells 9, 21) | list of least meat-free countries changes |
| `meat_companions` | yes, `meat_setup` stratifies and filters by country | all numbers move; one claim changes |
| `meat_replacements` | yes, same `meat_setup` | all numbers move; one robustness claim reverses |
| `global_structure`, `labels`, `breakdown` | no (`breakdown` reads only the committed consensus partition) | not re-run |

Unchanged: Table 1, Table 2, Figures 1-3, dish-type shares, vegan hubs, every `backbone_checks` cell outside the stratified
section. Full diffs and the re-run notebooks and CSVs are in `data.nosynch/_update_check/` (git-ignored).

## Conclusion changes

| Notebook | Claim | Old | New |
|---|---|---|---|
| meat_companions | FINDINGS "SE Asian companions": galangal within SE Asia | 1.02 (0.90-1.17) | **1.18 (1.07-1.31)**: "used as often with as without meat" no longer holds |
| | kaffir lime leaf / lemongrass within SE Asia | 1.22 / 1.55 | 1.74 / 1.95 |
| | crude OR -> within countries | 4.0-4.7 -> 1.2-2.0 | 6.0-7.2 -> 1.33-2.14 |
| | SE Asia sample (galangal) | 2,607 recipes | 6,126 recipes (mostly the newly split cookpad countries) |
| meat_replacements | robustness: reciprocal rank vs popularity, deciles from scored candidates only | manual +0.01, rules-only +0.13 | manual **+0.175 [0.08, 0.29]**, rules-only +0.06 [-0.01, 0.15] (pattern reverses) |
| | popularity baseline in that comparison | 0.65 | 0.47 |
| | headline reciprocal rank vs popularity, deciles of all candidates | +0.17 [0.06, 0.30] | +0.13 [0.03, 0.24] |
| diets | "Who cooks without meat", least meat-free (countries >= 2,000 recipes) | Vietnam 25%, Japan 27%, Indonesia 28%, Philippines 32% | **Thailand 19% (new), Vietnam 22%**, Japan 27%, Indonesia 27%, Philippines 32%, Malaysia 32% |

"Mostly confounding by country" still holds (the gap between crude and within-country ORs is larger); only the "no
association within SE Asia" sentence fails. In the diets table the top is unchanged (India 89%, Turkey, Algeria, Lebanon,
Finland, Israel 70-75%); Egypt goes 0.60 -> 0.51.

## Numeric drift, conclusion unchanged

| Notebook | Claim | Old | New |
|---|---|---|---|
| backbone_checks | recipes with a country | 871k | 922k |
| | links: pooled / by country / by region | 78,733 / 42,940 / 52,994 | 82,987 / 44,924 / 55,496 |
| | clustering by country vs pooled at equal size (structure.tex) | 0.46 vs 0.52 | 0.46 vs 0.51 |
| | assortativity by country (real / config.) | -0.22 / -0.14 | -0.22 / -0.15 |
| | degree attack by country (real) | 0.13 | 0.12 |
| | hubs losing most links | kecap manis, sweet soy sauce in the list | seasoning powder, mushroom bouillon instead; MSG, perilla oil, double cream stay |
| | hubs keeping their links | breadcrumb in the list | breadcrumb out; cheese, cocoa powder, onion in |
| | biggest hubs, stratified by country | salt in the top 10 | ginger instead |
| meat_companions | countries >= 500 savoury recipes per group / tested cells | 44 / 274 | 46 / 296 |
| | red wine OR; countries confirming | 5.0 (4.6-5.4); 27 of 29 | 5.00 (4.62-5.41); 27 of 29 |
| | juniper, brandy, port | 6/6, 7/8, 5/5 | 6/6, 7/8, 5/5 |
| | barbecue sauce | 4.4, 10/10 | 4.5, 12/12 |
| | ketchup | 2.4, 32/37 | 2.4, 33/40 |
| | taco seasoning OR | 3.67 | 3.55 (its 5/5 is no longer printed) |
| | prune OR | 3.36 | 3.30 |
| | tofu / chickpea OR | 0.46 / 0.37 | 0.44 / 0.36 |
| | jackfruit OR | 0.09 | 0.11 |
| | median pairing change | 0.10 | 0.09 |
| | degree ratio explained by usage / changed pairings | 52% / 13% | 56% / 12% |
| | dish-classifier robustness | 18 of top 20 | 17 of top 20 |
| meat_replacements | meats / candidates | 86 / 465 | 87 / 469 |
| | popularity [CI] | 0.714 [0.680, 0.747] | 0.721 [0.684, 0.755] |
| | context-vector gain / paired control / shuffled labels | 0.532 / 0.514 / 0.503 | 0.537 / 0.516 / 0.510 |
| | reciprocal rank, popularity-matched (popularity alone) | 0.62 (0.47) | 0.63 (0.51) |
| | confident cells | 30 in 17 meats | 28 in 17 meats |
| | chicken breast fillet -> silken tofu | passes | no longer passes (beef steak -> silken tofu still does) |
| | chicken ranks for lime / clove / curry powder | 361 / 441 / 325 of 465 | 409 / 458 / 254 of 469 |
| | legume substitutes: paired control / context vectors | 0.87 / 0.77 | 0.87 / 0.77 (comments 84 -> 86) |
| | nutrition vs popularity | -0.16 [-0.24, -0.07] | -0.16 [-0.24, -0.08] |
| | top-five hits over 9 meats: popularity / nutrition | 9 / 3 of 45 | 11 / 3 of 45 |
| | minimal pairs | 0.20% | 0.19% |

Not comparable: "tofu alone E 0.97, C 0.90" and "without tofu, 14 pairs" exist only as typed text in `meat_replacements`
markdown cell 47, with no output behind them.

## Other people's notebooks and report text

Roger updated his own notebooks and report numbers on his branch (`roger_new_metadata`, merged as PR #19, last commit
ce3a199). Jonas did not change them and has not re-checked them against Roger's notebooks. The report now reads, for the
numbers quoted in Jonas's sections:
- `diets.tex`: 5,163 ingredients with an origin (was 4,969; communities, Roger).
- `universal_roles.tex`: "72 links in at least 40 of the 51 countries with >= 2,000 recipes" (was 54 of 50;
  links_fusion, Roger). Check that the "255 shuffled" figure in the source comment was also updated.
- `cuisines.tex`: stratified clustering 0.46 against 0.51 (was 0.52), taken from this file.
- `diets.tex`: NMI with origin region 0.37 (was 0.36; communities cell 48, Roger).
- Still to verify by Roger: the world-map claim "least in East, Southeast and South Asia" in `universal_roles.tex`
  (communities).

Not looked at by anyone: Lucien's notebooks and `dataset.tex` (country and language coverage), and any notebook of his
that reads `site_country`, `site_region` or `detected_language`. The meat results of Jonas's notebooks have no report text
yet (section 4.7 is Lucien's), so the changed conclusions above must go into it when it is written.

## Steps if we switch to the new data

1. **Data.** Everyone runs `python download_data.py` (new `recipes.pkl`, hash `4f2704b7...48cb`). Decide whether to put
   `final.db` in `RAW_FILES`, otherwise everyone downloads 3.4 GB.
2. **Library.** Update the `load_recipes` docstring in `library/data.py` (new column `language`; `detected_language` has
   no missing values). Check that `README.md` says the same. Remember the missing country is `""`, not NaN (14,076 recipes).
3. **Re-run order**, each on its own branch, top to bottom, committed with outputs (CLAUDE.md):
   1. Roger: `communities` first (it writes `consensus_partition.csv`, which `breakdown` and `diets` read; the graph is
      unchanged, so check that the partition is identical), then `links_fusion` and `signatures`.
   2. Jonas: `backbone_checks`, `diets`, `meat_companions`, `meat_replacements` (about 25 minutes on 12 cores). `global_structure`,
      `labels` and `breakdown` need no re-run.
   3. Lucien: any notebook that uses country, region or language.
4. **Result CSVs.** Regenerate and commit the ones that changed. For Jonas: `meat_companions.csv`,
   `meat_pairing_change.csv`, `meat_replacements_*.csv`, `usda_check_sample.csv`. For Roger: `country_info.csv`,
   `signature_*.csv`, `cuisine_similarity_500.csv`, `country_agreement_1000.csv`, `fusion_*.csv`, `own_links.csv`,
   `region_markers.csv` (not checked).
5. **FINDINGS.md.** Replace the numbers in the Backbone checks (stratified table, hubs, 871k), Dietary profiles ("Who cooks
   without meat") and Meat companions and replacements sections with the tables above (rows "conclusion changes" first).
   Rewrite these sentences, not only their numbers: the SE Asia companions (galangal 1.02), the reciprocal-rank
   robustness sentence (+0.13 / +0.01 and the 0.65 baseline), the "least meat-free" list. Update the work-split
   agreement "Roger decides ... 500 / 2,000" if the thresholds change.
6. **Report.** `structure.tex` line 29 (0.46 vs 0.52 -> 0.51); `diets.tex` (NMI 0.36, 4,969 ingredients: after Roger's re-run);
   `universal_roles.tex` (54 links / 50 countries / 255 shuffled, world-map sentence: after Roger's re-run); `dataset.tex`
   (country and language coverage, once someone writes the data section). Update the "source of each number" comments
   at the end of the lines. Tables 1-2 and Figures 1-3 stay as they are.
7. **Hard-coded text in notebooks.** Markdown that quotes numbers must be edited by hand (re-running does not update it):
   `meat_replacements` cell 47 (tofu alone: put it into a code cell so it has an output), the findings tables at the end of
   each notebook, `signatures` cell 3 ("without language" is now 0).
8. **REPRODUCE.md.** Check the quoted numbers (sizes are unchanged; country counts are not listed there).
9. **Review.** `/code-review` on each branch before merging (CLAUDE.md), then one pass checking that every number in the
   report appears in a notebook output.

## If we do not switch

Copy `data.nosynch/_pre_update_backup/recipes.pkl` and `manifest.json` back to `data.nosynch/` (the manifest as
`.manifest.json`), and delete `data.nosynch/final.db`. Otherwise `download_data.py` will fetch the new files again.
