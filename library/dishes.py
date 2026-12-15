"""Dish type of a recipe, derived from the consensus communities of the backbone (analysis/communities.ipynb).

recipes.pkl has no dish category, so a recipe is classified by its ingredients: it gets the community that holds most
of them. The community labelled "sweet" (sugar, egg, butter, flour, ...) covers baking, desserts and most drinks.
"""
import numpy as np
import pandas as pd

from library.data import ROOT

DISH_TYPES = {0: "savoury Western", 1: "sweet", 2: "East Asia", 3: "Southeast Asia", 4: "South Asia", 5: "Americas",
              6: "West Africa"}
PARTITION = ROOT / "analysis" / "results" / "consensus_partition.csv"
# one typical ingredient per dish type: if communities.ipynb renumbers its communities, dish_types fails loudly
MARKERS = {"savoury Western": "olive oil", "sweet": "sugar", "East Asia": "soy sauce", "Southeast Asia": "fish sauce",
           "South Asia": "garam masala", "Americas": "tortilla", "West Africa": "palm oil"}


def dish_types(co, partition: pd.DataFrame | None = None) -> np.ndarray:
    """Dish type of every row of co.B (a Cooccurrence): one of DISH_TYPES' values, "tie" when two communities hold
    equally many of the recipe's ingredients, or "none" when no ingredient is in a large community.

    partition: the consensus partition (columns ingredient, community); read from analysis/results by default.
    """
    if partition is None:
        partition = pd.read_csv(PARTITION)
    by_name = pd.Series(partition["community"].to_numpy(), index=partition["ingredient"])
    wrong = {t: m for t, m in MARKERS.items() if DISH_TYPES.get(by_name.get(m)) != t}
    if wrong:
        raise ValueError(f"the partition's community ids no longer match DISH_TYPES (markers {wrong}); update DISH_TYPES")
    community = by_name.reindex(co.names).fillna(-1).astype(int).to_numpy()
    position = {cid: j for j, cid in enumerate(DISH_TYPES)}  # community ids need not be 0..6
    M = np.zeros((co.N, len(DISH_TYPES)))
    known = np.flatnonzero(np.isin(community, list(DISH_TYPES)))
    M[known, [position[c] for c in community[known]]] = 1
    counts = co.B @ M  # recipe x community: number of the recipe's ingredients in each community
    top_two = np.sort(counts, axis=1)[:, -2:]
    labels = np.array(list(DISH_TYPES.values()), dtype=object)[counts.argmax(axis=1)]
    labels[(top_two[:, 1] == top_two[:, 0]) & (top_two[:, 1] > 0)] = "tie"
    labels[counts.sum(axis=1) == 0] = "none"
    return labels
