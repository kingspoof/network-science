"""Ingredient co-occurrence: how many recipes every pair of ingredients shares, and which pairs share
significantly more than their popularity predicts (the backbone)."""
import warnings

import networkx as nx
import numpy as np
import pandas as pd
import scipy.sparse as sp
from scipy.sparse.csgraph import connected_components
from scipy.stats import poisson


def shared_recipes(B: sp.spmatrix) -> sp.coo_matrix:
    """Number of shared recipes of every ingredient pair, from a recipe x ingredient incidence matrix B.

    B.T @ B is the same as adding a clique per recipe, but done in one sparse multiplication.
    Only the upper triangle is kept, which also drops the diagonal (self loops).
    """
    return sp.triu(B.T @ B, k=1).tocoo()


def cooccurrence_graph(names: np.ndarray, W: sp.coo_matrix) -> nx.Graph:
    """Graph with every ingredient as a node, edge weight = number of shared recipes (W from shared_recipes)."""
    G = nx.Graph()
    G.add_nodes_from(names)
    G.add_weighted_edges_from(zip(names[W.row], names[W.col], W.data.tolist()))
    return G


def significant_links(shared: np.ndarray, expected: np.ndarray, n_ingredients: int, level: float = 0.01,
                      tail: str = "over") -> np.ndarray:
    """True for every ingredient pair that shares significantly more (tail="over") or fewer (tail="under")
    recipes than expected.

    Poisson approximation of the hypergeometric test, Bonferroni-corrected over all ingredient pairs.
    Only pairs that share at least one recipe are tested, so "under" cannot see pairs that never co-occur.
    Pairs of rare ingredients have expected counts far below 1 and are practically never significant "under".
    """
    p = poisson.sf(shared - 1, expected) if tail == "over" else poisson.cdf(shared, expected)
    return p < level / (n_ingredients * (n_ingredients - 1) / 2)


def drop_low_degree(G: nx.Graph, min_degree: int = 50) -> nx.Graph:
    """Remove nodes with fewer than min_degree links (one pass, degrees taken in G), keep the largest component."""
    H = G.subgraph([node for node, degree in G.degree() if degree >= min_degree])
    return H.subgraph(max(nx.connected_components(H), key=len)).copy()


class Cooccurrence:
    """Recipe x ingredient incidence and shared recipes per ingredient pair, built from ingredient_info.pkl.

    Attributes:
        names: ingredient names, in the order of ingredient_info (column order of B)
        pairs: one row per use of an ingredient in a recipe (columns 'name' and 'recipe_ids')
        B: sparse recipe x ingredient matrix, B[r, i] = 1 if recipe r uses ingredient i
        R, N: number of recipes and ingredients
        n: number of recipes per ingredient
        W: shared recipes per ingredient pair (upper triangle, COO), W.row / W.col index into names
    """

    def __init__(self, ingredient_info: pd.DataFrame, recipe_subset=None):
        """recipe_subset: optional collection of recipe ids (e.g. one country or diet). Only these recipes are used;
        all ingredients stay in names, those without a recipe in the subset get n = 0."""
        self.names = ingredient_info["name"].to_numpy()
        self.pairs = ingredient_info[["name", "recipe_ids"]].explode("recipe_ids")
        if recipe_subset is not None:
            self.pairs = self.pairs[self.pairs["recipe_ids"].isin(set(recipe_subset))]
        ingredient = pd.Categorical(self.pairs["name"], categories=ingredient_info["name"]).codes
        recipe, recipe_ids = pd.factorize(self.pairs["recipe_ids"])
        self.recipe_ids = np.asarray(recipe_ids)  # recipe id of every row of B
        self.B = sp.csr_matrix(
            (np.ones(len(self.pairs), np.int32), (recipe, ingredient)),
            shape=(len(recipe_ids), len(self.names)),
        )
        self._set_incidence(self.B)

    @classmethod
    def from_incidence(cls, B: sp.spmatrix, names: np.ndarray) -> "Cooccurrence":
        """Build from a recipe x ingredient 0/1 matrix directly (e.g. a shuffled one); pairs is then None."""
        co = cls.__new__(cls)
        co.names, co.pairs, co.recipe_ids = np.asarray(names), None, None
        co._set_incidence(sp.csr_matrix(B))
        return co

    def _set_incidence(self, B: sp.csr_matrix):
        self.B = B
        self.R, self.N = B.shape
        self.n = np.asarray(B.sum(axis=0)).ravel()
        self.W = shared_recipes(B)

    def expected(self, factor: float = 1.0) -> np.ndarray:
        """Shared recipes of every pair in W if ingredients were placed in recipes independently: n_i * n_j / R.

        factor scales this, e.g. to account for long recipes making any pair more likely to co-occur.
        """
        return factor * self.n[self.W.row] * self.n[self.W.col] / self.R

    def stratified_expected(self, labels: np.ndarray) -> np.ndarray:
        """Expected shared recipes of every pair in W if ingredients were placed independently WITHIN each group:
        sum over groups g of n_i,g * n_j,g / R_g. labels: one group (e.g. country) per row of B.

        Pairs that are only frequent together because both belong to the same groups (e.g. cuisines) are then no
        longer more frequent than expected."""
        labels = np.asarray(labels)
        if len(labels) != self.B.shape[0] or pd.isna(labels).any():
            raise ValueError("labels needs one group per recipe (row of B) and no missing values; map them to e.g. ''")
        expected = np.zeros(len(self.W.data))
        for g in np.unique(labels):
            Bg = self.B[labels == g]
            ng = np.asarray(Bg.sum(axis=0)).ravel().astype(float)
            expected += ng[self.W.row] * ng[self.W.col] / Bg.shape[0]
        return expected

    def significant_links(self, level: float = 0.01, factor: float = 1.0, tail: str = "over",
                          expected: np.ndarray | None = None) -> np.ndarray:
        """Boolean mask over the pairs in W: True if the pair belongs to the backbone at this level
        (tail="over"), or to the anti-network of pairs that avoid each other (tail="under").
        expected: optional expected counts per pair in W (e.g. stratified_expected), instead of expected(factor)."""
        expected = self.expected(factor) if expected is None else expected
        return significant_links(self.W.data, expected, self.N, level, tail)

    def log_pvalues(self, factor: float = 1.0, expected: np.ndarray | None = None) -> np.ndarray:
        """Log p-value of every pair in W for sharing at least as many recipes as observed (small = strong link).
        Logs keep the order of pairs whose p-values would underflow to 0."""
        expected = self.expected(factor) if expected is None else expected
        return poisson.logsf(self.W.data - 1, expected)

    def top_links(self, k: int, factor: float = 1.0, expected: np.ndarray | None = None,
                  min_expected: float | None = None, seed: int | None = None) -> np.ndarray:
        """Boolean mask over the pairs in W: the k pairs with the smallest p-values.

        With k = significant_links().sum() this is the backbone. Choosing the same k in a null model compares
        networks of equal size, whatever the significance level (in a null model almost nothing is significant).
        min_expected: only pairs with at least this expected count compete. In a null model the smallest p-values
        otherwise go to rare ingredients that meet once by chance (expected << 1), where the test is meaningless.
        seed: break ties between equal p-values at random (default: by storage order)."""
        logp = self.log_pvalues(factor, expected)
        eligible = np.ones(len(logp), dtype=bool)
        if min_expected is not None:
            eligible = (self.expected(factor) if expected is None else expected) >= min_expected
            logp = np.where(eligible, logp, np.inf)
        if seed is None:
            order = np.argsort(logp, kind="stable")
        else:
            order = np.lexsort((np.random.default_rng(seed).random(len(logp)), logp))
        if eligible.sum() < k:
            warnings.warn(f"top_links: only {int(eligible.sum())} pairs have expected >= {min_expected}, fewer than k={k}; "
                          "the backbone is smaller than asked for", stacklevel=2)
        keep = np.zeros(len(self.W.data), dtype=bool)
        keep[order[:k]] = True
        return keep & eligible

    def adjacency(self, keep: np.ndarray) -> tuple[sp.csr_matrix, np.ndarray]:
        """Unweighted symmetric adjacency matrix of the pairs selected by keep, restricted to the largest connected
        component, and the names of its nodes (row order). For library.measures and library.robustness."""
        A = sp.csr_matrix((np.ones(keep.sum()), (self.W.row[keep], self.W.col[keep])), shape=(self.N, self.N))
        A = (A + A.T).tocsr()
        labels = connected_components(A, directed=False)[1]
        nodes = np.flatnonzero(labels == np.bincount(labels).argmax())
        return A[nodes][:, nodes], self.names[nodes]

    def graph(self) -> nx.Graph:
        """The full weighted co-occurrence graph, with every ingredient (as saved in ingredient_graph.gml)."""
        return cooccurrence_graph(self.names, self.W)

    def network(self, keep: np.ndarray, weighted: bool = True) -> nx.Graph:
        """Graph of the pairs in W selected by the mask keep, restricted to its largest connected component.

        Weighted by the number of shared recipes, unless weighted=False.
        """
        G = nx.Graph()
        a, b = self.names[self.W.row[keep]], self.names[self.W.col[keep]]
        if weighted:
            G.add_weighted_edges_from(zip(a, b, self.W.data[keep].tolist()))
        else:
            G.add_edges_from(zip(a, b))
        return G.subgraph(max(nx.connected_components(G), key=len)).copy()
