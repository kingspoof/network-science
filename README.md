# Global Culinary Topologies

Network science analysis of a global ingredient co-occurrence network (HS26 Network Science).

## Setup

```bash
# 1. Create and activate the venv (name is already in .gitignore)
python -m venv .network-science
source .network-science/bin/activate        # macOS / Linux
.network-science\Scripts\activate           # Windows

# 2. Install dependencies
pip install -r requirements.txt

# 3. Download the data into data.nosynch/ (~455 MB)
python download_data.py
```

Run `python download_data.py` again whenever the data in the bucket is updated:
it only fetches files that changed. Use `--all` to also get the databases `recipes.db` (raw, ~9.6 GB) and `final.db` (~3.4 GB).

## Data

Hosted in the Hugging Face bucket [thasprinkly/recipies](https://huggingface.co/buckets/thasprinkly/recipies).
`data.nosynch/` is git-ignored, so nothing in it is ever committed.

| File | Content |
|---|---|
| `ingredient_graph.gml` | Ingredient co-occurrence graph (undirected, edge weight = number of shared recipes) |
| `recipes.pkl` | Recipe metadata: domain, country, region, `language` (the website's configured language, use this one), `detected_language` (language detector, wrong for whole websites) |
| `ingredients.pkl` | Recipe → ingredient mapping |
| `ingredient_info.pkl` | Diet, food group, allergens per ingredient |
| `ingredient_embeddings.pkl` | Embedding per ingredient (columns `name`, `embedding`), made by `preprocessing/embedding.ipynb` with a local EmbeddingGemma model |
| `recipes.db` | Raw scraped SQLite database (only with `--all`) |
| `final.db` | SQLite database behind the current files (only with `--all`) |
| `usda/` | External: USDA FoodData Central, SR Legacy (April 2018, CSV zip; US government data, public domain), downloaded from fdc.nal.usda.gov and checked by SHA-256; protein, fat and energy per 100 g for the meat replacements. Read from the zip, not extracted |
| `recipe1msubs/` | External: Recipe1MSubs ingredient substitution pairs from user comments (Fatemi et al. 2023, CC BY-NC 4.0), downloaded from Meta's server and checked by SHA-256; ground truth for the meat replacements |

Load them from a notebook in `analysis/` or `preprocessing/` with the loaders in `library/`:

```python
import sys
sys.path.append("..")
from library import load_graph, load_ingredient_info, load_ingredients, load_recipes
```

## Updating the data

Whoever regenerates the files (`preprocessing/conversion.ipynb` → `graph_builder.ipynb`)
uploads them to the bucket; everyone else just reruns `python download_data.py`.

## Structure

- `preprocessing/`: building the dataset and graph from `recipes.db`
- `analysis/`: one notebook per person / topic, to avoid merge conflicts
- `analysis/results/`: small results committed to git (e.g. from `girvan_newman_full.py`)
- `library/`: code shared by several notebooks and scripts
  - `data.py`: `DATA_DIR` and loaders for the files in `data.nosynch/`
  - `cooccurrence.py`: `Cooccurrence` (recipe x ingredient matrix `B`, shared recipes per pair `W`,
    the significance test for the backbone, and the full / backbone graphs). Also: `Cooccurrence(info,
    recipe_subset=...)` and `Cooccurrence.from_incidence(B, names)` for subsets; `significant_links(tail="under")`
    for the anti-network; `stratified_expected(labels)` (expected counts within groups, e.g. countries);
    `log_pvalues`; `top_links(k, min_expected=..., seed=...)` (the k strongest pairs, for equal-size null
    comparisons); `adjacency(keep)` (sparse matrix of the largest component, for `measures` / `robustness`);
    `drop_low_degree`
  - `randomisation.py`: `randomise_ingredient_graphs` and `shuffled_cooccurrences`, the recipe-shuffle null model;
    `configuration_model` (degree-preserving link swaps), `erdos_renyi`
  - `measures.py`: `measures` (clustering, path length, assortativity), `knn_curve`
  - `robustness.py`: `attack`, `random_failure`, `degree_order`, `betweenness_order`, `breakdown_point`
  - `diet.py`: `recipe_diets` (diet of every recipe, derived from its ingredients) and `diet_subset`
    (recipe ids of one diet, for `Cooccurrence(info, recipe_subset=...)`)
  - `dishes.py`: `dish_types` (dish type of every recipe: the consensus community from `communities.ipynb` that holds
    most of its ingredients, e.g. "sweet" for baking and drinks; "tie" if two communities tie)
  - `substitutes.py`: `recipe1msubs_pairs` (Recipe1MSubs pairs mapped onto our ingredient names, with how each name
    was matched, its diet, food group and meat family); manual corrections in `MANUAL_MATCHES`, words that are
    never dropped when matching in `CLASS_WORDS` and `GENERIC_HEADS`
  - `nutrition.py`: USDA FoodData Central (SR Legacy) per 100 g for our ingredients: `load_usda`, `match_usda` (maps our
    names onto USDA foods by fixed rules, the food group of the ingredient picks between foods with the same words,
    varieties that the rules cannot tell apart are combined by their median, plural words are made singular with `inflect`, plus
    manual corrections in `USDA_MANUAL`; every row says how it matched and whether it is scored) and `nutrition_similarity`
    (meats x candidates, minus the distance in protein share, fat share and log protein per 100 g).
  - `replacements.py`: meat replacements from context vectors (see `analysis/meat_replacements.ipynb`): `meat_setup`
    (groups, strata and masks per recipe and ingredient), `run_replacements` (PPMI context vectors, gain and reciprocal
    rank over several matched samples, with a recipe bootstrap and a label-shuffled null), `replacement_scores` (one
    matched sample), `paired_neighbours` (paired control), `minimal_pairs`, and the evaluation against Recipe1MSubs:
    `percentile_of_substitutes`, `matched_percentile`. All of these are re-exported from `library`; `bootstrap_mean`,
    `cluster_bootstrap_mean` and `matched_rows` are imported from `library.replacements`

If a function is copied into a second notebook, move it into `library/` instead.
