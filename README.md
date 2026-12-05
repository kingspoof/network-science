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

Load from a notebook in `analysis/` or `preprocessing/` with relative paths, e.g.
`nx.read_gml("../data.nosynch/ingredient_graph.gml")`.

## Updating the data

Whoever regenerates the files (`preprocessing/conversion.ipynb` → `graph_builder.ipynb`)
uploads them to the bucket; everyone else just reruns `python download_data.py`.

## Structure

- `preprocessing/`: building the dataset and graph from `recipes.db`
- `analysis/`: one notebook per person / topic, to avoid merge conflicts
