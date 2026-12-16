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

## 4.1 Structure beyond popularity

| Claim | Notebook, section |
|---|---|
| Full network and backbone against the configuration model | [`global_structure.ipynb`](analysis/global_structure.ipynb), Networks and §2–3 |
| Hubs of the full network and the backbone | [`global_structure.ipynb`](analysis/global_structure.ipynb), Networks |
| Restricted backbone: clustering 2.8x vs shuffled 1.7x; length-corrected 3.1x vs 1.5x | [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §1 (fair comparison) and §2 (length-corrected comparison) |
| Disassortativity −0.23 vs −0.13; restricted gaps −0.18 / −0.01, corrected −0.20 / −0.41 | [`global_structure.ipynb`](analysis/global_structure.ipynb) §2; [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §1 and §2 |
| Results hold for a stricter level (0.53 vs 0.13, breakdown 0.13 vs 0.19) and with the length correction (0.52 vs 0.11) | [`global_structure.ipynb`](analysis/global_structure.ipynb) §4 |
| **Table 1**: clustering, assortativity, path length and breakdown of the full network, the backbone, the stricter level and the length correction, each with its configuration model | [`global_structure.ipynb`](analysis/global_structure.ipynb) §2 (table), §3 (breakdown table), §4 (sensitivity table); typed into [`report/src/structure.tex`](report/src/structure.tex) by hand |
| **Figure 1**: clustering and assortativity, real vs shuffled recipes, without and with the length correction | [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §2, figure cell after the length-corrected comparison → [`report/figures/backbone_checks_nulls.pdf`](report/figures/backbone_checks_nulls.pdf) |

## 4.5 Universal roles

| Claim | Notebook, section |
|---|---|
| 7 large communities, 2 functional (58% of the ingredients), used across regions | [`communities.ipynb`](analysis/communities.ipynb) §8 (consensus partition, world map); [`breakdown.ipynb`](analysis/breakdown.ipynb), community sizes |
| Modularity 0.52 vs 0.14 (10 rewired networks) | [`communities.ipynb`](analysis/communities.ipynb) §7 and §8 |
| 54 universal links (255 with shuffled country labels) | [`links_fusion.ipynb`](analysis/links_fusion.ipynb) Part 1, §1 |
| 127 connector and 79 provincial hubs | [`breakdown.ipynb`](analysis/breakdown.ipynb) §2b |
| Breakdown at 15%: component of 2,665, pieces of at most 8, 2,372 single ingredients; satellites 43% vs 31–32% in the configuration model | [`breakdown.ipynb`](analysis/breakdown.ipynb) §1, satellite check |
| Allergen and animal-product removal against random (column `random draws >= observed`) | [`breakdown.ipynb`](analysis/breakdown.ipynb) §3–4 |
| **Figure 2**: degree attack; allergen and animal-product removal | [`breakdown.ipynb`](analysis/breakdown.ipynb), figure cell before the findings → [`report/figures/breakdown_removal.pdf`](report/figures/breakdown_removal.pdf) |

## 4.6 Dietary categories

| Claim | Notebook, section |
|---|---|
| NMI with diet 0.09 vs origin region 0.36 (consensus partition) | [`communities.ipynb`](analysis/communities.ipynb) §8; origin regions §5 |
| **Table 2**: diet backbones (100,000 recipes, 3 seeds) and a same-size sample of all recipes: clustering, assortativity, path length, breakdown, each with its configuration model | [`diets.ipynb`](analysis/diets.ipynb) §1 (structure table); typed into [`report/src/diets.tex`](report/src/diets.tex) by hand |
| Dish types per diet; Japan a third of the pescatarian recipes | [`diets.ipynb`](analysis/diets.ipynb) §2 |
| Ingredients nearly absent from the omnivore backbone, hubs in the vegan one | [`diets.ipynb`](analysis/diets.ipynb) §4 |
| **Figure 3**: dish types per diet | [`diets.ipynb`](analysis/diets.ipynb) §2, figure cell → [`report/figures/diets_dishes.pdf`](report/figures/diets_dishes.pdf) |
