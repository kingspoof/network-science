# Switching to `final.db` (note, 2026-12-20)

`data.nosynch/final.db` (3.4 GB) replaces the raw `recipes.db` (9.6 GB). Checked against the current
`data.nosynch/*.pkl` with the filter of `conversion.ipynb` (>= 3 ingredients per recipe, >= 15 recipes per ingredient).

## What changed

| Part | Change |
|---|---|
| Recipe -> ingredient pairs | **none**: after filtering the same 936,212 recipes, 8,612 ingredients, 8,879,680 pairs |
| Labels (diet, food group, allergens) | **none**: all 8,612 identical |
| `ingredient_graph.gml`, backbone, communities, centralities, embeddings | **unaffected** (built from ingredients only) |
| `site_country` | 50,763 recipes newly assigned: cookpad.com by page path (ID 12,219, VN 8,287, MY 7,146, TH 6,862, EG 2,435, SA 1,890, BD 885), elwasfa.com and supermama.me -> EG |
| `site_region` | 39,724 cookpad.com recipes move from Global to their country's region (Southeast Asia 38,839 -> 73,353; Global 52,220 -> 12,496) |
| recipes without country | 64,839 -> 14,076 (kitchenstories.com 10,823 and four small sites) |
| `detected_language` | now set for every recipe (was missing for 441,445, 47%); 441,445 values changed |
| `language` (configured language of the site, or the page's label on multilingual sites) | new in the conversion: the table has it, `conversion.ipynb` does not load it yet |
| countries | still 88; with >= 500 recipes 68 -> 69, >= 2,000 recipes 50 -> 51 |

So only the recipe metadata changes, and only analyses by country, region or language can change.

## Steps

1. Done (2026-12-20). **`config.yaml`**: `database_path` -> `data.nosynch/final.db` (now the crawler's `recipes.db`).
2. Done (2026-12-20). **`preprocessing/conversion.ipynb`**: also select `language`
   (`select id, domain, site_country, site_region, language, detected_language from recipes`); re-run.
   Expected output: 956,688 recipes before, 936,212 after filtering. Only `recipes.pkl` should differ from the old files;
   `ingredients.pkl` and `ingredient_info.pkl` must come out identical (check, e.g. compare with `DataFrame.equals`).
3. Done (2026-12-20). **`library/data.py`**: add `language` to the `load_recipes` docstring.
4. **No need** to re-run `graph_builder.ipynb`, `embedding.ipynb` or the centrality files.
5. Uploaded by hand (2026-12-20; bucket holds both recipes.db and final.db until the team decides). **Upload** `recipes.pkl` (and `final.db` in place of `recipes.db`) to the Hugging Face bucket; in `download_data.py`
   rename `RAW_FILES = {"recipes.db"}` to `final.db` and the size in the `--all` help text (9.6 GB -> 3.4 GB).
6. **Re-run the notebooks that read country, region or language**, owners per FINDINGS.md / git history:

   | Notebook | Uses | Owner | Expected effect |
   |---|---|---|---|
   | `analysis/signatures.ipynb` | country, region, language (23 uses) | Roger | 69 countries >= 500 recipes; cookpad countries gain recipes; the language analysis no longer excludes 47% of recipes (its text says "without language: 441,445") |
   | `analysis/links_fusion.ipynb` | country, region | Roger | fusion by country / region pairs |
   | `analysis/communities.ipynb` | country, region (website test) | Roger | website concentration per community |
   | `analysis/backbone_checks.ipynb` | country (stratified null, Japan check) | Jonas | small; Japan share unchanged (15.0%) |
   | `analysis/diets.ipynb`, `meat_companions.ipynb`, `meat_replacements.ipynb` (via `library/replacements.py`) | country matching | Jonas | small: more recipes can be matched by country |
   | `analysis/substitution.ipynb` | country / region | Lucien | check |
   | `preprocessing/community_creation.ipynb` | country, region, language | Lucien | check |

   Results CSVs that depend on country / region and need re-writing by those notebooks: `country_info.csv`,
   `country_agreement_1000.csv`, `cuisine_similarity_500.csv`, `fusion_by_country.csv`, `fusion_region_pairs.csv`,
   `signature_ingredients.csv`, `signature_triangles.csv`, `region_markers.csv`, `own_links.csv`.
7. **Update the numbers in the text**: `FINDINGS.md` (47% without language, 68 / 50 countries, website test), and
   `report/src/dataset.tex` (no-country 64,839, Global 52,220, langdetect coverage 52.9%, agreement 93.6% -> 93.3%,
   the TODO on why 47% had no language).

## Open questions

- Is `final.db` really final? Changing the data after the report numbers are written means another round of step 6.
- Decide as a team before re-running (step 6 touches Roger's and Jonas's results).
