# Reproduce the report

Setup and data: see `README.md` (venv, `pip install -r requirements.txt`, `python download_data.py`).
Run a notebook top to bottom from `analysis/`: `jupyter nbconvert --to notebook --execute --inplace <notebook>.ipynb`.
Run [`communities.ipynb`](analysis/communities.ipynb) first: it writes `analysis/results/consensus_partition.csv`,
which `breakdown.ipynb` and `diets.ipynb` read (it also downloads a world map, so it needs internet).

Sections 3.1, 3.2, 4.1, 4.5 and 4.6 written by Jonas Zürcher.

Every figure is saved by its notebook into `report/figures/`. Numbers without an output file are printed in the
notebook cell named.

## 3.1 Network and backbone

| Claim | Notebook, section |
|---|---|
| Two-mode projection; backbone test (Poisson, Bonferroni, level 0.01); measures | [`library/cooccurrence.py`](library/cooccurrence.py) (`significant_links`), [`library/measures.py`](library/measures.py) |
| Sizes: full 8,612 / 1,748,421; backbone 6,516 / 84,089 | [`global_structure.ipynb`](analysis/global_structure.ipynb), Networks |
| Sensitivity: stricter level; recipe-length correction, factor R·Σ_r s_r(s_r−1)/(Σ_r s_r)² = 1.07 (s_r = ingredients in recipe r); significant pairs on shuffled recipes about 715 per shuffle without it, 11–13 with it | [`global_structure.ipynb`](analysis/global_structure.ipynb) §4; [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §2 |

## 3.2 Null models

| Claim | Notebook, section |
|---|---|
| Configuration model: 3 seeds for global measures, 1 seed for attack curves and sensitivity | [`library/randomisation.py`](library/randomisation.py); [`global_structure.ipynb`](analysis/global_structure.ipynb) §2–4 |
| Shuffled recipes (5 seeds) | [`library/randomisation.py`](library/randomisation.py); [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §1 |
| Equal-size backbones (strongest pairs) | [`library/cooccurrence.py`](library/cooccurrence.py) (`top_links`) |
| Restricted backbone: 62,083 of 84,102 pairs, 4,431 ingredients; length-corrected 58,240 and 4,372 | [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §1 (fair comparison) and §2 (length-corrected comparison) |
| Degree-matched random removal (9 degree bins, 20 draws) | [`breakdown.ipynb`](analysis/breakdown.ipynb) §3 |

## 3.4 Communities and cuisines

| Claim | Notebook, section |
|---|---|
| Louvain, Leiden and label propagation (50 seeds each); consensus partition of the Louvain runs | [`communities.ipynb`](analysis/communities.ipynb) §4 and §8 |
| Region of origin (1.5 times, 20 recipes; 5,163 ingredients); NMI and its value for shuffled labels | [`communities.ipynb`](analysis/communities.ipynb) §5 |
| Signature profile over 1,173 ingredients; minimums of 500 and 2,000 recipes | [`signatures.ipynb`](analysis/signatures.ipynb), Two results to agree on, §1 and §4 |
| Cuisine similarity (500 recipes, 10 samples) and clustering | [`signatures.ipynb`](analysis/signatures.ipynb) §7 |
| Expected count within countries; control with random groups (3 seeds) | [`links_fusion.ipynb`](analysis/links_fusion.ipynb) Part 1, §2 |

## 4.1 Structure beyond popularity

| Claim | Notebook, section |
|---|---|
| Full network and backbone against the configuration model | [`global_structure.ipynb`](analysis/global_structure.ipynb), Networks and §2–3 |
| Hubs of the full network and the backbone; water, salt, sugar around rank 20 in the backbone | [`global_structure.ipynb`](analysis/global_structure.ipynb), Networks; [`breakdown.ipynb`](analysis/breakdown.ipynb) §1 (degree table) |
| Restricted backbone, excess clustering = ratio to the configuration model − 1: real 1.80, shuffled 0.72 (40%); length-corrected 2.06 and 0.50 (24%) | [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §1 (fair comparison) and §2 (length-corrected comparison) |
| Disassortativity −0.23 vs −0.13; origin unclear: restricted gaps −0.18 / −0.01, corrected −0.20 / −0.41 | [`global_structure.ipynb`](analysis/global_structure.ipynb) §2; [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §1 and §2 |
| Higher clustering holds for a stricter level (0.53 vs 0.13) and with the length correction (0.52 vs 0.11) | [`global_structure.ipynb`](analysis/global_structure.ipynb) §4 |
| **Table 1**: clustering, assortativity, average distance and breakdown of the full network, the backbone, the stricter level and the length correction, each with its configuration model | [`global_structure.ipynb`](analysis/global_structure.ipynb) §2 (table), §3 (breakdown table), §4 (sensitivity table); typed into [`report/src/structure.tex`](report/src/structure.tex) by hand |
| **Figure 1**: clustering and assortativity, real vs shuffled recipes, without and with the length correction | [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §2, figure cell after the length-corrected comparison → [`report/figures/backbone_checks_nulls.pdf`](report/figures/backbone_checks_nulls.pdf) |

## 4.3 Regional communities

Numbers of 4.3, 4.4 and 5 come from the new `recipes.pkl` (from `final.db`); the comments in the `.tex` files give the old value where it differs.

| Claim | Notebook, section |
|---|---|
| Consensus partition: 22 communities, 7 with at least 10 ingredients; sizes and top ingredients; NMI with origin, food group, diet; membership score | [`communities.ipynb`](analysis/communities.ipynb) §8 |
| Use of each community per region; **Figure**: community map | [`communities.ipynb`](analysis/communities.ipynb) §8, report figure cell → [`report/figures/communities_map.pdf`](report/figures/communities_map.pdf) |
| Stability of Louvain, Leiden, label propagation; Girvan-Newman; rewired networks, significance levels | [`communities.ipynb`](analysis/communities.ipynb) §4, §6, §7 |
| Removing single websites | [`communities.ipynb`](analysis/communities.ipynb) §9 |

## 4.4 Regional cuisines

| Claim | Notebook, section |
|---|---|
| Signature ingredients; signature triangles, mirepoix | [`signatures.ipynb`](analysis/signatures.ipynb) §5 and §6; `analysis/results/signature_ingredients.csv`, `signature_triangles.csv` |
| Region and language against profile correlation | [`signatures.ipynb`](analysis/signatures.ipynb) §3 |
| Clusters, silhouette, NMI; **Figure**: cuisine map | [`signatures.ipynb`](analysis/signatures.ipynb) §7, report figure cell → [`report/figures/signatures_cuisine_map.pdf`](report/figures/signatures_cuisine_map.pdf) |
| Links lost within countries and regions; communities of the stratified backbone | [`links_fusion.ipynb`](analysis/links_fusion.ipynb) Part 1, §2 |
| Clustering of the stratified backbone (0.46 vs 0.51) | [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §3 (Jonas) |
| Fusion recipes | [`links_fusion.ipynb`](analysis/links_fusion.ipynb) Part 2, §4 and §5 |

## 4.5 Shared hubs and robustness

| Claim | Notebook, section |
|---|---|
| 22 consensus communities, 7 with at least 10 ingredients; savoury Western and sweet hold 58% and are used across regions | [`communities.ipynb`](analysis/communities.ipynb) §8 (consensus partition, world map); [`breakdown.ipynb`](analysis/breakdown.ipynb), community sizes |
| Modularity 0.52 vs 0.14 (10 rewired networks) | [`communities.ipynb`](analysis/communities.ipynb) §7 and §8 |
| 72 universal links in 51 countries (365 with shuffled country labels) | [`links_fusion.ipynb`](analysis/links_fusion.ipynb) Part 1, §1 |
| Roles (hub z ≥ 2.5; connector 0.30 < P ≤ 0.75; provincial P ≤ 0.30): 127 connector, 79 provincial, 1 kinless hub | [`breakdown.ipynb`](analysis/breakdown.ipynb) §2b |
| Breakdown at 15%: component of 2,665, pieces of at most 8, 2,372 single ingredients; satellites 43% vs 31–32% in the configuration model; each of the five largest communities about half in the largest component at 15%; restricted backbone: shuffled recipes also break early (0.02 vs 0.10) | [`breakdown.ipynb`](analysis/breakdown.ipynb) §1 (community table, satellite check); [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §1 (fair comparison, degree attack columns) |
| Allergen and animal-product removal against random (column `random draws >= observed`); 9 degree bins, top bin 65–926 (printed in §3) | [`breakdown.ipynb`](analysis/breakdown.ipynb) §3–4 |
| **Figure 2**: targeted attack; allergen and animal-product removal | [`breakdown.ipynb`](analysis/breakdown.ipynb), last figure cell → [`report/figures/breakdown_removal.pdf`](report/figures/breakdown_removal.pdf) |

## 4.6 Diets

| Claim | Notebook, section |
|---|---|
| **Table 2**: diet backbones (100,000 recipes, 3 seeds) and a same-size sample of all recipes: clustering, assortativity, average distance, breakdown, each with its configuration model | [`diets.ipynb`](analysis/diets.ipynb) §1 (structure table); typed into [`report/src/diets.tex`](report/src/diets.tex) by hand |
| Dish types per diet | [`diets.ipynb`](analysis/diets.ipynb) §2 |
| Ingredients nearly absent from the omnivore backbone, degree 30–48 in the vegan one | [`diets.ipynb`](analysis/diets.ipynb) §4 |
| **Figure 3**: dish types per diet | [`diets.ipynb`](analysis/diets.ipynb) §2, figure cell → [`report/figures/diets_dishes.pdf`](report/figures/diets_dishes.pdf) |

## 4.7 Substitutes: meat paragraph

| Claim | Notebook, section |
|---|---|
| 354 of 771 meat comments scored; percentile of the context vectors and of popularity | [`meat_replacements.ipynb`](analysis/meat_replacements.ipynb) §4 |
| Intervals clustered by unique pair; tofu alone against equally popular candidates | [`meat_replacements.ipynb`](analysis/meat_replacements.ipynb) §4.2 |
| Reciprocal-rank top-five lists (8 of 45 against 12) | [`meat_replacements.ipynb`](analysis/meat_replacements.ipynb) §4.3 |
