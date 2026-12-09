"""Exact Girvan-Newman (edge betweenness) on the whole unweighted backbone.

Too slow for the notebook: every removal needs all shortest paths again, and the backbone has 84k links.
This script spreads each betweenness computation over several processes (split by source node, which gives
exactly the same values), recomputes only the component that lost a link, and saves a checkpoint every few
minutes, so it can be stopped and started again.

    python analysis/girvan_newman_full.py            # from the repo root; resumes if a checkpoint exists
    python analysis/girvan_newman_full.py --workers 8

Output in data.nosynch/girvan_newman_full/:
    progress.log         one line per minute: links removed, communities, modularity
    splits.csv           every time a community splits: step, number of communities, modularity Q
    best_partition.csv   ingredient -> community at the highest Q seen so far
    checkpoint.npz       removal order so far (used to resume)
"""
import argparse
import ctypes
import multiprocessing as mp
import sys
import time
from pathlib import Path

import igraph as ig
import networkx as nx
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix, triu
from scipy.stats import poisson

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data.nosynch" / "girvan_newman_full"
LOCAL_BELOW = 300  # components with fewer nodes are recomputed in the main process


def build_backbone(level=0.01):
    """Same network as communities.ipynb: significance backbone, largest component, unweighted."""
    info = pd.read_pickle(ROOT / "data.nosynch" / "ingredient_info.pkl")
    pairs = info[["name", "recipe_ids"]].explode("recipe_ids")
    ingredient = pd.Categorical(pairs["name"], categories=info["name"]).codes
    recipe = pd.factorize(pairs["recipe_ids"])[0]
    B = csr_matrix((np.ones(len(pairs), np.int32), (recipe, ingredient)))
    names = info["name"].to_numpy()
    R, N = B.shape
    n = np.asarray(B.sum(axis=0)).ravel()
    W = triu(B.T @ B, k=1).tocoo()
    keep = poisson.sf(W.data - 1, n[W.row] * n[W.col] / R) < level / (N * (N - 1) / 2)
    G = nx.Graph()
    G.add_edges_from(zip(names[W.row[keep]], names[W.col[keep]]))
    G = G.subgraph(max(nx.connected_components(G), key=len))
    nodes = list(G.nodes)
    index = {name: i for i, name in enumerate(nodes)}
    edges = np.array([(index[u], index[v]) for u, v in G.edges()], dtype=np.int64)
    return nodes, edges


def worker(connection, n_nodes, edges):
    """Keeps its own copy of the graph, applies the same deletions, computes betweenness from given sources."""
    g = ig.Graph(n=n_nodes, edges=edges.tolist())
    while True:
        message = connection.recv()
        if message is None:
            return
        deletions, sources = message
        for e in deletions:
            g.delete_edges(e)
        connection.send(np.array(g.edge_betweenness(directed=False, sources=sources), dtype=np.float64)
                        if sources else None)


def keep_awake():
    """Ask Windows not to go to sleep while this process runs (no admin rights needed)."""
    if sys.platform == "win32":
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)  # CONTINUOUS | SYSTEM_REQUIRED


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--workers", type=int, default=max(1, mp.cpu_count() - 2))
    parser.add_argument("--checkpoint-minutes", type=float, default=5)
    parser.add_argument("--level", type=float, default=0.01, help="significance level (only for testing)")
    args = parser.parse_args()
    global OUT
    if args.level != 0.01:
        OUT = OUT.with_name(f"girvan_newman_level_{args.level:g}")
    OUT.mkdir(parents=True, exist_ok=True)
    keep_awake()
    log = open(OUT / "progress.log", "a", buffering=1)

    def say(text):
        line = f"{time.strftime('%Y-%m-%d %H:%M:%S')}  {text}"
        print(line, flush=True)
        log.write(line + "\n")

    nodes, all_edges = build_backbone(args.level)
    original = ig.Graph(n=len(nodes), edges=all_edges.tolist())
    say(f"backbone: {len(nodes)} nodes, {len(all_edges)} links, {args.workers} workers")

    # resume: igraph keeps the order of the remaining edges, so rebuilding from them gives the same edge ids
    removed, splits = [], []
    if (OUT / "checkpoint.npz").exists():
        saved = np.load(OUT / "checkpoint.npz")
        removed = saved["removed"].tolist()
        if (OUT / "splits.csv").exists():
            splits = pd.read_csv(OUT / "splits.csv").to_dict("records")
        say(f"resuming after {len(removed)} removals")
    alive = np.ones(len(all_edges), bool)
    alive[removed] = False
    orig_id = np.flatnonzero(alive)
    ends = all_edges[orig_id].copy()
    g = ig.Graph(n=len(nodes), edges=ends.tolist())

    connections, processes = [], []
    for _ in range(args.workers):
        parent, child = mp.Pipe()
        p = mp.Process(target=worker, args=(child, len(nodes), ends), daemon=True)
        p.start()
        connections.append(parent)
        processes.append(p)
    pending = []  # deletions the workers have not applied yet

    def betweenness(sources):
        nonlocal pending
        if len(sources) < LOCAL_BELOW:
            return np.array(g.edge_betweenness(directed=False, sources=sources), dtype=np.float64)
        chunks = np.array_split(np.array(sources), len(connections))
        for connection, chunk in zip(connections, chunks):
            connection.send((pending, chunk.tolist()))
        pending = []
        results = [connection.recv() for connection in connections]
        return sum(r for r in results if r is not None)

    def save():
        np.savez(OUT / "checkpoint.npz", removed=np.array(removed, dtype=np.int64))
        pd.DataFrame(splits).to_csv(OUT / "splits.csv", index=False)

    def record_split(step):
        membership = g.connected_components().membership
        Q = original.modularity(membership)
        best = max((s["modularity"] for s in splits), default=-1)
        splits.append({"links_removed": step, "communities": max(membership) + 1, "modularity": Q})
        if Q > best:
            pd.DataFrame({"ingredient": nodes, "community": membership}).to_csv(
                OUT / "best_partition.csv", index=False)
            say(f"new best: Q = {Q:.4f} at {max(membership) + 1} communities ({step} links removed)")

    started = time.time()
    btw = betweenness(list(range(len(nodes))))
    say(f"first betweenness took {time.time() - started:.1f}s")
    last_save = last_log = time.time()
    total = len(all_edges)

    while len(orig_id):
        e = int(np.argmax(btw))
        u, v = (int(x) for x in ends[e])
        g.delete_edges(e)
        pending.append(e)
        removed.append(int(orig_id[e]))
        btw, orig_id, ends = np.delete(btw, e), np.delete(orig_id, e), np.delete(ends, e, axis=0)

        component = g.subcomponent(u)
        if v not in set(component):
            affected = set(component) | set(g.subcomponent(v))
            record_split(len(removed))
        else:
            affected = set(component)
        if len(affected) > 1 and len(orig_id):
            fresh = betweenness(sorted(affected))
            inside = np.isin(ends[:, 0], list(affected))
            btw[inside] = fresh[inside]

        now = time.time()
        if now - last_log > 60:
            last_log = now
            done = len(removed) / total
            say(f"{len(removed)}/{total} links removed ({done:.1%}), "
                f"{splits[-1]['communities'] if splits else 1} communities, "
                f"component of the last removed link: {len(component)} nodes, "
                f"elapsed {(now - started) / 3600:.2f} h")
        if now - last_save > args.checkpoint_minutes * 60:
            last_save = now
            save()

    save()
    for connection in connections:
        connection.send(None)
    best = max(splits, key=lambda s: s["modularity"])
    say(f"done in {(time.time() - started) / 3600:.2f} h. Highest Q = {best['modularity']:.4f} "
        f"at {best['communities']} communities -> best_partition.csv")


if __name__ == "__main__":
    main()
