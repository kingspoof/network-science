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
it only fetches files that changed. Use `--all` to also get the raw `recipes.db` (~9.6 GB).

## Data

Hosted in the Hugging Face bucket [thasprinkly/recipies](https://huggingface.co/buckets/thasprinkly/recipies).
`data.nosynch/` is git-ignored, so nothing in it is ever committed.

| File | Content |
|---|---|
| `ingredient_graph.gml` | Ingredient co-occurrence graph (undirected, edge weight = number of shared recipes) |
| `recipes.pkl` | Recipe metadata: domain, country, region, language |
| `ingredients.pkl` | Recipe → ingredient mapping |
| `ingredient_info.pkl` | Diet, food group, allergens per ingredient |
| `recipes.db` | Raw scraped SQLite database (only with `--all`) |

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
    the significance test for the backbone, and the full / backbone graphs)
  - `randomisation.py`: `randomise_ingredient_graphs`, the recipe-shuffle null model
  - `diet.py`: `recipe_diets` (diet of every recipe, derived from its ingredients) and `diet_subset`
    (recipe ids of one diet, for `Cooccurrence(info, recipe_subset=...)`)
  - `dishes.py`: `dish_types` (dish type of every recipe: the consensus community from `communities.ipynb` that holds
    most of its ingredients, e.g. "sweet" for baking and drinks; "tie" if two communities tie)

If a function is copied into a second notebook, move it into `library/` instead.
