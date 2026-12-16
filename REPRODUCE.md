# Reproduce the report

Setup and data: see `README.md` (venv, `pip install -r requirements.txt`, `python download_data.py`).
Run a notebook top to bottom from `analysis/`: `jupyter nbconvert --to notebook --execute --inplace <notebook>.ipynb`.

Sections 3.1, 3.2, 4.1, 4.5 and 4.6 written by Jonas Zürcher.

Every figure is saved by its notebook into `report/figures/`. Numbers without an output file are printed in the
notebook cell named.

## 3.1 Network and backbone

| Claim | Notebook, section |
|---|---|
| Two-mode projection; backbone test (Poisson, Bonferroni, level 0.01); measures | [`library/cooccurrence.py`](library/cooccurrence.py) (`significant_links`), [`library/measures.py`](library/measures.py) |
| Sizes: full 8,612 / 1,748,421; backbone 6,516 / 84,089 | [`global_structure.ipynb`](analysis/global_structure.ipynb), Networks |
| Sensitivity: stricter level, recipe-length correction (factor 1.07) | [`global_structure.ipynb`](analysis/global_structure.ipynb) §4; [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §2 |
| Recipe diet labels; 15,730 recipes of unknown diet | [`library/diet.py`](library/diet.py); [`diets.ipynb`](analysis/diets.ipynb), first cells |

## 3.2 Null models

| Claim | Notebook, section |
|---|---|
| Configuration model (3 seeds), shuffled recipes (5 seeds), equal-size backbones | [`library/randomisation.py`](library/randomisation.py); [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §1 |
| Restricted backbone: 62,083 of 84,102 pairs, 4,431 ingredients | [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §1 (fair comparison) |
| Degree-matched random removal (deciles, 20 draws) | [`breakdown.ipynb`](analysis/breakdown.ipynb) §3 |

## 4.1 Structure beyond popularity

| Claim | Notebook, section |
|---|---|
| Full network and backbone against the configuration model; random-graph path length | [`global_structure.ipynb`](analysis/global_structure.ipynb) §2–3 |
| Hubs of the full network and the backbone | [`global_structure.ipynb`](analysis/global_structure.ipynb), Networks |
| Restricted backbone: clustering 2.8–3.1x vs shuffled 1.4–1.7x | [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §1 (fair comparison) and §2 (length-corrected comparison) |
| Disassortativity −0.23 vs −0.13; the shuffled comparison flips with the length correction | [`global_structure.ipynb`](analysis/global_structure.ipynb) §2; [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §1 and §2 |
| Results hold for a stricter level (0.53 vs 0.13), with the length correction (0.52 vs 0.11) and without Japan (0.53, −0.22) | [`global_structure.ipynb`](analysis/global_structure.ipynb) §4; [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §4 |
| **Figure 1**: clustering and assortativity, real vs shuffled recipes, without and with the length correction | [`backbone_checks.ipynb`](analysis/backbone_checks.ipynb) §2, figure cell after the length-corrected comparison → [`report/figures/backbone_checks_nulls.pdf`](report/figures/backbone_checks_nulls.pdf) |

## 4.5 Universal roles

| Claim | Notebook, section |
|---|---|
| 7 large communities, 2 functional; modularity 0.52 vs 0.14 | [`communities.ipynb`](analysis/communities.ipynb) |
| 54 universal links (null 255) | [`links_fusion.ipynb`](analysis/links_fusion.ipynb) part 1 |
| 127 connector and 79 provincial hubs | [`breakdown.ipynb`](analysis/breakdown.ipynb) §2b |
| Breakdown at 15%: component of 2,665, pieces of at most 8 | [`breakdown.ipynb`](analysis/breakdown.ipynb) §1 |
| Satellites: 2,372 (43%), configuration model 31–32% | [`breakdown.ipynb`](analysis/breakdown.ipynb) §1, satellite check |
| Allergen and animal-product removal against random (column `random draws >= observed`) | [`breakdown.ipynb`](analysis/breakdown.ipynb) §3–4 |
| **Figure 2**: degree attack; allergen and animal-product removal | [`breakdown.ipynb`](analysis/breakdown.ipynb), figure cell before the findings → [`report/figures/breakdown_removal.pdf`](report/figures/breakdown_removal.pdf) |

## 4.6 Dietary categories

| Claim | Notebook, section |
|---|---|
| NMI with diet 0.09 vs origin region 0.36 (consensus partition) | [`communities.ipynb`](analysis/communities.ipynb) |
| Diet backbones (100,000 recipes, 3 seeds): clustering, path length, breakdown, assortativity | [`diets.ipynb`](analysis/diets.ipynb) §1 |
| Dish types per diet; vegan risers | [`diets.ipynb`](analysis/diets.ipynb) §2 and §4 |
| Diet label error rate (hand-checked random sample) | [`labels.ipynb`](analysis/labels.ipynb) §1.2 → [`analysis/results/label_sample.csv`](analysis/results/label_sample.csv) |
| **Figure 3**: dish types per diet | [`diets.ipynb`](analysis/diets.ipynb) §2, figure cell → [`report/figures/diets_dishes.pdf`](report/figures/diets_dishes.pdf) |
