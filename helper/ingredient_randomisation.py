import numpy as np
import pandas as pd
import networkx as nx
import scipy.sparse as sp


def randomise_ingredient_graphs(ingredients: pd.DataFrame, n: int, seed: int | None = None) -> list[nx.Graph]:
  """
  Build n randomised ingredient co-occurrence graphs as a null model for the real one.

  The ingredients are shuffled across recipes, so every recipe keeps its number of ingredients
  and every ingredient keeps the number of recipes it appears in, but which ingredients are combined
  is random. Each shuffled recipe table is then turned into a graph the same way as in
  preprocessing/graph_builder.ipynb (edge weight = number of shared recipes).

  ingredients: recipe -> ingredient table with the columns 'recipe_id' and 'name' (ingredients.pkl)
  n: number of randomised graphs to generate
  seed: random seed, for reproducible graphs
  """
  rng = np.random.default_rng(seed)
  recipe_idx, _ = pd.factorize(ingredients['recipe_id'])
  ingredient_codes, names = pd.factorize(ingredients['name'])
  names = np.asarray(names)
  n_recipes, n_ingredients = recipe_idx.max() + 1, len(names)

  graphs = []
  for _ in range(n):
    # shuffling the ingredient column keeps both the recipe sizes and the ingredient frequencies
    codes = rng.permutation(ingredient_codes)

    # the shuffle can put the same ingredient twice into a recipe. reshuffle those rows together with
    # an equal number of random rows (a permutation of a subset keeps the frequencies) until none are left
    while True:
      key = recipe_idx.astype(np.int64) * n_ingredients + codes
      order = np.argsort(key)
      duplicates = order[1:][key[order][1:] == key[order][:-1]]
      if len(duplicates) == 0:
        break
      rows = np.unique(np.concatenate([duplicates, rng.integers(0, len(codes), len(duplicates))]))
      codes[rows] = rng.permutation(codes[rows])

    # same construction as graph_builder.ipynb: B.T @ B counts the shared recipes of every ingredient pair
    B = sp.csr_matrix(
      (np.ones(len(codes), dtype=np.int32), (recipe_idx, codes)),
      shape=(n_recipes, n_ingredients),
    )
    C = sp.triu(B.T @ B, k=1).tocoo()  # upper triangle only, drops the diagonal (self loops)

    G = nx.Graph()
    G.add_nodes_from(names)
    G.add_weighted_edges_from(zip(names[C.row], names[C.col], C.data.tolist()))
    graphs.append(G)

  return graphs
