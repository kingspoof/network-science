import networkx as nx
import numpy as np
import pandas as pd
import scipy.sparse as sp

from library.cooccurrence import Cooccurrence, cooccurrence_graph, shared_recipes


def randomise_ingredient_graphs(ingredients: pd.DataFrame, n: int, seed: int | None = None) -> list[nx.Graph]:
    """
    Build n randomised ingredient co-occurrence graphs as a null model for the real one.

    The ingredients are shuffled across recipes, so every recipe keeps its number of ingredients
    and every ingredient keeps the number of recipes it appears in, but which ingredients are combined
    is random. Each shuffled recipe table is then turned into a graph the same way as the real one
    (Cooccurrence.graph: edge weight = number of shared recipes).

    ingredients: recipe -> ingredient table with the columns 'recipe_id' and 'name' (ingredients.pkl)
    n: number of randomised graphs to generate
    seed: random seed, for reproducible graphs
    """
    names = np.asarray(pd.factorize(ingredients['name'])[1])
    graphs = []
    for B in _shuffled_incidences(ingredients, n, seed):
        graphs.append(cooccurrence_graph(names, shared_recipes(B)))

    return graphs


def shuffled_cooccurrences(ingredients: pd.DataFrame, n: int, seed: int | None = None):
    """Yield n Cooccurrence objects built on shuffled recipes (same shuffle as randomise_ingredient_graphs):
    every recipe keeps its size and every ingredient its number of recipes, the combinations are random.
    Use them like the real Cooccurrence, e.g. co.top_links(k) for a backbone of the same size as the real one.
    Caution: the columns follow pd.factorize(ingredients['name']) (order of first appearance, only ingredients that occur
    in a recipe), not ingredient_info['name'] as in Cooccurrence(info). Masks or indices built on the real object do not
    fit, look names up via co.names, and N (hence the Bonferroni denominator) differs slightly."""
    names = np.asarray(pd.factorize(ingredients['name'])[1])
    for B in _shuffled_incidences(ingredients, n, seed):
        yield Cooccurrence.from_incidence(B, names)


def _shuffled_incidences(ingredients: pd.DataFrame, n: int, seed: int | None):
    """Yield n shuffled recipe x ingredient matrices; columns in the order of pd.factorize(ingredients['name'])."""
    rng = np.random.default_rng(seed)
    recipe_idx, _ = pd.factorize(ingredients['recipe_id'])
    ingredient_codes, names = pd.factorize(ingredients['name'])
    n_recipes, n_ingredients = recipe_idx.max() + 1, len(names)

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

        yield sp.csr_matrix(
            (np.ones(len(codes), dtype=np.int32), (recipe_idx, codes)),
            shape=(n_recipes, n_ingredients),
        )


def configuration_model(A, seed, rounds=5):
    """Degree-preserving randomisation. One round = as many swap attempts as there are links."""
    rng = np.random.default_rng(seed)
    size = A.shape[0]
    upper = sp.triu(A, k=1).tocoo()
    start, end = upper.row.tolist(), upper.col.tolist()
    E = len(start)

    def key(a, b):  # one number per link, independent of direction
        return a * size + b if a < b else b * size + a

    links = {key(a, b) for a, b in zip(start, end)}
    for _ in range(rounds):
        for x, y, flip in zip(rng.integers(E, size=E).tolist(), rng.integers(E, size=E).tolist(),
                              (rng.random(E) < 0.5).tolist()):
            a, b = start[x], end[x]
            c, d = (end[y], start[y]) if flip else (start[y], end[y])
            if a == d or c == b:
                continue
            new1, new2 = key(a, d), key(c, b)
            if new1 in links or new2 in links:
                continue
            links.difference_update((key(a, b), key(c, d)))
            links.update((new1, new2))
            end[x], start[y], end[y] = d, c, b

    R = sp.csr_matrix((np.ones(E), (start, end)), shape=A.shape)
    return (R + R.T).tocsr()


def erdos_renyi(A, seed):
    G = nx.gnm_random_graph(A.shape[0], A.nnz // 2, seed=seed)
    return nx.to_scipy_sparse_array(G, format="csr")
