"""Paths to and loaders for the files in data.nosynch/ (downloaded with download_data.py, see README)."""
from pathlib import Path

import networkx as nx
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data.nosynch"


def load_ingredient_info() -> pd.DataFrame:
    """One row per ingredient: name, num_mentions, recipe_ids, diet, food_group, allergens."""
    return pd.read_pickle(DATA_DIR / "ingredient_info.pkl")


def load_recipes() -> pd.DataFrame:
    """One row per recipe: id, domain, site_country, site_region, language, detected_language, num_ingredients."""
    return pd.read_pickle(DATA_DIR / "recipes.pkl")


def load_ingredients() -> pd.DataFrame:
    """Recipe -> ingredient table with the columns 'recipe_id' and 'name'."""
    return pd.read_pickle(DATA_DIR / "ingredients.pkl")


def load_graph() -> nx.Graph:
    """The full co-occurrence graph built by preprocessing/graph_builder.ipynb."""
    return nx.read_gml(DATA_DIR / "ingredient_graph.gml")

def load_embeddings() -> pd.DataFrame:
    """The embeddings for each ingredient, as a DataFrame with index=ingredient name and columns=embedding dimensions."""
    return pd.read_pickle(DATA_DIR / "ingredient_embeddings.pkl")
