"""Global measures of an unweighted network given as a symmetric scipy sparse adjacency matrix."""
import numpy as np


def measures(A):
    """Exact average clustering, average path length and degree assortativity."""
    M = A.toarray().astype(np.float32)
    degree = M.sum(axis=1).astype(float)

    triangles = ((M @ M) * M).sum(axis=1) / 2
    possible = degree * (degree - 1) / 2
    clustering = np.divide(triangles, possible, out=np.zeros_like(degree), where=possible > 0).mean()

    reached = (M > 0) | np.eye(len(M), dtype=bool)
    step, total, count = 1, degree.sum(), degree.sum()
    while not reached.all():
        step += 1
        new = ((reached.astype(np.float32) @ M) > 0) & ~reached
        if not new.any():
            break
        total += step * new.sum()
        count += new.sum()
        reached |= new

    i, j = A.nonzero()
    return {"clustering": clustering, "path length": total / count,
            "assortativity": np.corrcoef(degree[i], degree[j])[0, 1]}


def knn_curve(A):
    """Average neighbour degree as a function of degree, in logarithmic bins."""
    degree = np.diff(A.indptr)
    neighbour_degree = (A @ degree) / degree
    which = np.digitize(degree, np.logspace(np.log10(degree.min()), np.log10(degree.max() + 1), 25))
    return np.array([(degree[which == b].mean(), neighbour_degree[which == b].mean())
                     for b in np.unique(which)]).T
