"""Graph metrics for architecture diagrams."""

import math


def _degree(edges, components):
    degree = {c: 0 for c in components}
    for (a, b), w in edges.items():
        degree[a] = degree.get(a, 0) + w
        degree[b] = degree.get(b, 0) + w
    return degree


def compute_metrics(components, edges):
    """Return a dict of graph-level and per-component metrics."""
    n = len(components)
    m = len(edges)  # unique (src,dst) pairs count once

    # directed possible edges = n*(n-1)
    max_edges = n * (n - 1) if n > 0 else 0
    density = (m / max_edges) if max_edges else 0.0

    degree = _degree(edges, components)

    # average in/out degree (directed): sum over unique edges
    total_weight = sum(edges.values())
    avg_degree = (total_weight * 2 / n) if n else 0.0

    # modularity-ish (cluster) score: how many edges are internal-ish
    # simple proxy: ratio of components with degree>0 (connectedness)
    connected = sum(1 for c in components if degree.get(c, 0) > 0)

    top = sorted(components, key=lambda c: degree.get(c, 0), reverse=True)[:10]
    most_rel = [c for c in components if degree.get(c, 0) >= 2]

    return {
        "components": n,
        "relationships": m,
        "density": round(density, 4),
        "avg_degree": round(avg_degree, 2),
        "connected_components": connected,
        "top_components": [
            {"name": c, "degree": degree.get(c, 0)} for c in top
        ],
        "highly_connected": most_rel,
        "degree": degree,
    }
