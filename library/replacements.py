"""Meat replacements from context vectors: which meat-free ingredient is used in the contexts in which a meat is used?

The context of an ingredient x in a group of recipes is its vector of PPMI values with all context ingredients y:
PPMI(x, y) = max(0, log(observed shared recipes / expected)), where the expected count is stratified (sum over strata s
of n_x,s * n_y,s / R_s, the strata being country x recipe length) and only pairs with expected >= 1 count (below that
the test is meaningless, see CLAUDE.md). Context ingredients are only those allowed in meat-free cooking, so the
omnivore and the meat-free vectors of a candidate have the same dimensions; x itself and the candidate are removed
from every comparison.

A candidate c takes the place of a meat m if c, cooked WITHOUT meat, appears in the contexts of m, more than c cooked
in omnivore recipes does (omnivore cooking shows the contexts of the meat itself: lime and clove are cooked with
the meats, whatever they replace):
    gain(m, c)        = cos(m_omni, c_free) - cos(m_omni, c_omni)
    specificity(m, c) = gain(m, c) - mean over meats of gain(., c)             (generic fillers have none)
    rr(m, c)          = 1 / rank of m among all omnivore ingredients x ordered by cos(c_free, x_omni)
                        (does c take the place of this meat, or of something else, e.g. oyster sauce?)

Both groups are matched in size within country x length (matched_rows), otherwise the smaller group has sparser
vectors and every cosine falls for power reasons. The null shuffles the group labels inside those strata
(shuffled_labels) and runs the same pipeline.
"""
from types import SimpleNamespace

import numpy as np
import pandas as pd
import scipy.sparse as sp

from library.cooccurrence import Cooccurrence
from library.diet import recipe_diets
from library.dishes import dish_types
from library.data import load_recipes

PAIR = ["meat-free", "omnivore"]
LENGTH_BINS = [4, 6, 8, 10, 12, 15, 20]


def meat_setup(info: pd.DataFrame) -> SimpleNamespace:
    """Everything the meat notebooks derive from ingredient_info: the incidence matrix B, per recipe its group
    (meat-free = vegan + vegetarian, omnivore, or ""), country, whether it is usable (savoury, with a country) and its
    stratum (country | recipe length without meat), and per ingredient the masks meat / plant / meat_free_ok."""
    co = Cooccurrence(info)
    B = co.B.tocsr()
    ids = co.recipe_ids.astype(np.int64)
    diet = recipe_diets(info).reindex(ids).to_numpy()
    country = load_recipes().set_index("id").loc[ids, "site_country"].to_numpy()
    dish = dish_types(co)
    ingredient = info.set_index("name").reindex(co.names)
    meat = (ingredient["diet"] == "meat").to_numpy()
    size_wo_meat = np.asarray(B @ (~meat).astype(float)).ravel()
    length_bin = np.digitize(size_wo_meat, LENGTH_BINS).astype(str)
    return SimpleNamespace(
        co=co, B=B, names=co.names, diet=diet, country=country, ingredient=ingredient,
        group=np.select([np.isin(diet, ["vegan", "vegetarian"]), diet == "omnivore"], PAIR, ""),
        usable=~np.isin(dish, ["sweet", "tie", "none"]) & (country != ""),
        strata=np.char.add(np.char.add(country.astype(str), "|"), length_bin),
        meat=meat, plant=(ingredient["diet"] == "vegan").to_numpy(),
        meat_free_ok=ingredient["diet"].isin(["vegan", "vegetarian"]).to_numpy(),
        col={name: i for i, name in enumerate(co.names)})


def matched_rows(group, strata, usable, seed, shuffle_labels=None):
    """Rows of B per group, the same number in every stratum: all rows of the smaller group and a random subset of the
    larger. shuffle_labels: group labels to use instead of group (for the null)."""
    labels = group if shuffle_labels is None else shuffle_labels
    rng = np.random.default_rng(seed)
    rows = np.flatnonzero(usable & np.isin(labels, PAIR))
    table = pd.DataFrame({"row": rows, "group": labels[rows], "key": strata[rows]})
    picked = {g: [] for g in PAIR}
    for _, part in table.groupby("key"):
        members = {g: part.loc[part["group"] == g, "row"].to_numpy() for g in PAIR}
        n = min(len(m) for m in members.values())
        for g in PAIR:
            if n:
                picked[g].append(rng.choice(members[g], n, replace=False))
    return {g: np.concatenate(p) if p else np.array([], dtype=int) for g, p in picked.items()}


def shuffled_labels(group, strata, usable, seed):
    """The group labels permuted among the usable recipes of each stratum (same counts per stratum, no real difference)."""
    rng = np.random.default_rng(10_000 + seed)
    out = group.copy()
    rows = np.flatnonzero(usable & np.isin(group, PAIR))
    for _, part in pd.Series(rows).groupby(strata[rows]):
        idx = part.to_numpy()
        out[idx] = rng.permutation(group[idx])
    return out


def context_ppmi(B, rows, strata, targets, contexts, weights=None, min_expected=1.0, keep=None, rng=None):
    """PPMI of every target ingredient with every context ingredient over the recipes `rows` (array of ints),
    stratified expected counts, entries with expected < min_expected set to 0. Shape (len(targets), len(contexts)).

    weights: optional weight per row (e.g. Poisson(1) for a bootstrap); duplicated recipes count in observed and expected.
    keep: optional probability per target of keeping each of its recipes (thinning, needs rng); the target then behaves
    like an ingredient that is rarer by that factor, in observed and expected counts alike.
    An ingredient is never its own context (diagonal 0)."""
    w = np.ones(len(rows)) if weights is None else np.asarray(weights, dtype=float)
    Bg = B[rows]
    Bx, By = Bg[:, targets], Bg[:, contexts]
    if keep is not None:
        Bx = Bx.tocoo()
        kept = rng.random(Bx.nnz) < np.asarray(keep)[Bx.col]
        Bx = sp.csr_matrix((Bx.data[kept], (Bx.row[kept], Bx.col[kept])), shape=Bx.shape)
    obs = ((sp.diags(w) @ Bx).T @ By).toarray()
    codes, inv = np.unique(strata[rows], return_inverse=True)
    S = sp.csr_matrix((w, (inv, np.arange(len(rows)))), shape=(len(codes), len(rows)))
    size = np.asarray(S.sum(axis=1)).ravel()
    Nx, Ny = (S @ Bx).toarray(), (S @ By).toarray()
    expected = (Nx / np.where(size > 0, size, 1)[:, None]).T @ Ny
    with np.errstate(divide="ignore", invalid="ignore"):
        ppmi = np.where((expected >= min_expected) & (obs > 0), np.log(obs / expected), 0.0)
    ppmi = np.maximum(ppmi, 0).astype(np.float32)
    position = {c: j for j, c in enumerate(contexts)}
    for i, t in enumerate(targets):
        if t in position:
            ppmi[i, position[t]] = 0
    return ppmi


def _cosines(A, Bm, drop_a=None, drop_b=None):
    """Cosine of every row of A with every row of Bm (float64). drop_a[i, j]: squared value of A[i]'s dimension that is
    removed when A[i] is compared with Bm[j] (likewise drop_b); the dot product is unaffected because the other vector
    is 0 in that dimension."""
    a2 = (A.astype(np.float64) ** 2).sum(axis=1)[:, None] - (0 if drop_a is None else drop_a)
    b2 = (Bm.astype(np.float64) ** 2).sum(axis=1)[None, :] - (0 if drop_b is None else drop_b)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.nan_to_num((A @ Bm.T) / np.sqrt(np.maximum(a2, 1e-12) * np.maximum(b2, 1e-12)))


def replacement_scores(B, strata, omni_rows, free_rows, meats, candidates, contexts, omni_weights=None,
                       free_weights=None, min_expected=1.0, seed=0, equalise=True):
    """gain and rr (both meats x candidates) for one pair of matched samples (see the module text).

    equalise: a candidate's recipes in the larger of the two groups are thinned to the number in the smaller group
    (gain only), so cos(m, c_free) and cos(m, c_omni) rest on equally many recipes. Without it the gain correlates with
    log(n_free / n_omni) (0.4-0.6 for chicken): candidates used mostly without meat have sparse omnivore vectors and look
    meat-free-specific for that reason alone. rr uses the unthinned vectors."""
    rng = np.random.default_rng(seed)
    contexts, candidates = np.asarray(contexts), np.asarray(candidates)
    pos = {c: j for j, c in enumerate(contexts)}
    cpos = np.array([pos[c] for c in candidates])

    def counts(rows, weights):
        w = 1.0 if weights is None else np.asarray(weights, dtype=float)[:, None]
        return np.asarray(B[rows][:, candidates].multiply(w).sum(axis=0)).ravel()

    n_free, n_omni = counts(free_rows, free_weights), counts(omni_rows, omni_weights)
    keep_free = np.minimum(1, n_omni / np.maximum(n_free, 1)) if equalise else None
    keep_omni = np.minimum(1, n_free / np.maximum(n_omni, 1)) if equalise else None
    ppmi = lambda rows, targets, weights, keep=None: context_ppmi(B, rows, strata, targets, contexts, weights,
                                                                  min_expected, keep, rng)
    M = ppmi(omni_rows, meats, omni_weights)
    drop_m = M[:, cpos].astype(np.float64) ** 2                      # meats x candidates: the candidate's own dimension

    Cf, Co = ppmi(free_rows, candidates, free_weights, keep_free), ppmi(omni_rows, candidates, omni_weights, keep_omni)
    gain = _cosines(M, Cf, drop_a=drop_m) - _cosines(M, Co, drop_a=drop_m)

    # reciprocal rank: candidate c (meat-free, unthinned) against all omnivore ingredients x = meats + candidates
    Cf, Co = ppmi(free_rows, candidates, free_weights), ppmi(omni_rows, candidates, omni_weights)
    X = np.vstack([M, Co])
    xpos = np.array([pos.get(i, -1) for i in np.concatenate([meats, candidates])])
    drop_c = np.where(xpos[None, :] >= 0, Cf[:, np.maximum(xpos, 0)].astype(np.float64) ** 2, 0)    # c's dimension x
    drop_x = np.vstack([drop_m, X[len(meats):, cpos].astype(np.float64) ** 2]).T                     # x's dimension c
    score = _cosines(Cf, X, drop_a=drop_c, drop_b=drop_x)
    score[np.arange(len(candidates)), len(meats) + np.arange(len(candidates))] = -np.inf  # a candidate is not its own rival
    rr = np.empty((len(meats), len(candidates)))
    for k in range(len(candidates)):
        rr[:, k] = 1.0 / (1 + (score[k][None, :] > score[k, :len(meats)][:, None]).sum(axis=1))
    return gain, rr


def run_replacements(d, seeds=range(5), n_boot=40, n_null=20, min_meat=300, min_candidate=200, min_context=50,
                     min_expected=1.0, progress=None):
    """Context-vector replacement scores with seeds, a recipe bootstrap and the label-shuffled null (d = meat_setup).

    Meats: diet "meat" with >= min_meat omnivore recipes in the matched sample of the first seed; candidates: allowed in
    meat-free cooking with >= min_candidate recipes in BOTH groups; contexts: allowed in meat-free cooking with
    >= min_context recipes. The sets are fixed for all replicates, so replicates are comparable.

    Returns a namespace: meats, candidates (ingredient indices), gain / rr (point estimate: mean over seeds),
    boot_gain / boot_rr (n_boot x meats x candidates; each replicate = one seed's matched sample with Poisson(1) recipe
    weights), null_gain (n_null x meats x candidates: labels shuffled inside the country x length strata, then matched
    and scored like the real data), n_free, n_omni (candidate recipes in the matched sample of the first seed)."""
    first = matched_rows(d.group, d.strata, d.usable, list(seeds)[0])
    count = {g: np.asarray(d.B[first[g]].sum(axis=0)).ravel() for g in PAIR}
    meats = np.flatnonzero(d.meat & (count["omnivore"] >= min_meat))
    candidates = np.flatnonzero(d.meat_free_ok & (count["omnivore"] >= min_candidate) & (count["meat-free"] >= min_candidate))
    contexts = np.flatnonzero(d.meat_free_ok & (count["omnivore"] + count["meat-free"] >= min_context))
    kw = dict(meats=meats, candidates=candidates, contexts=contexts, min_expected=min_expected)
    tick = progress or (lambda *a: None)

    def score(rows, seed, weights=False):
        w = {g: np.random.default_rng(777 + seed).poisson(1.0, len(rows[g])) if weights else None for g in PAIR}
        return replacement_scores(d.B, d.strata, rows["omnivore"], rows["meat-free"], omni_weights=w["omnivore"],
                                  free_weights=w["meat-free"], seed=seed, **kw)

    samples = {s: matched_rows(d.group, d.strata, d.usable, s) for s in seeds}
    point = [score(samples[s], s) for s in seeds]
    tick("seeds", len(point))
    seeds = list(seeds)
    boot = [score(samples[seeds[b % len(seeds)]], 500 + b, weights=True) for b in range(n_boot)]
    tick("bootstrap", len(boot))
    null = []
    for j in range(n_null):
        labels = shuffled_labels(d.group, d.strata, d.usable, j)
        null.append(score(matched_rows(d.group, d.strata, d.usable, 900 + j, shuffle_labels=labels), 900 + j)[0])
    tick("null", len(null))
    return SimpleNamespace(
        meats=meats, candidates=candidates, contexts=contexts,
        gain=np.mean([p[0] for p in point], axis=0), rr=np.mean([p[1] for p in point], axis=0),
        seed_gain=np.array([p[0] for p in point]),
        boot_gain=np.array([b[0] for b in boot]), boot_rr=np.array([b[1] for b in boot]), null_gain=np.array(null),
        n_free=count["meat-free"][candidates], n_omni=count["omnivore"][candidates])
