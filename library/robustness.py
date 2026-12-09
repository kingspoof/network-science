"""Robustness of a network (symmetric scipy sparse adjacency matrix) to node removal.

attack follows the size of the largest connected component, as a share of the original nodes, while nodes are
removed in a given order; fractions are the shares of removed nodes at which it is evaluated."""
import networkx as nx
import numpy as np
import scipy.sparse.csgraph as sp_csgraph

FRACTIONS = np.linspace(0, 0.99, 100)


def attack(A, order, fractions=FRACTIONS):
    S = []
    for f in fractions:
        keep = order[int(f * len(order)):]
        labels = sp_csgraph.connected_components(A[keep][:, keep], directed=False)[1]
        S.append(np.bincount(labels).max() / len(order))
    return np.array(S)


def random_failure(A, runs=10):
    rng = np.random.default_rng(0)
    return np.mean([attack(A, rng.permutation(A.shape[0])) for _ in range(runs)], axis=0)


def degree_order(A):
    degree = np.diff(A.indptr).astype(float)
    order = []
    for _ in range(len(degree)):
        node = degree.argmax()
        order.append(node)
        degree[A.indices[A.indptr[node]:A.indptr[node + 1]]] -= 1
        degree[node] = -np.inf
    return np.array(order)


def betweenness_order(A):
    score = nx.betweenness_centrality(nx.from_scipy_sparse_array(A), k=200, seed=0)
    return np.argsort([-score[i] for i in range(A.shape[0])])


def breakdown_point(S, fractions=FRACTIONS):
    below = np.flatnonzero(S < 0.5 * (1 - fractions))
    return f"{fractions[below[0]]:.2f}" if len(below) else "> 0.99"
