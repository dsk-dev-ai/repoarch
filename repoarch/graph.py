"""Build a component graph from parsed file dependencies."""

import os


def _component_for(file_path: str) -> str:
    """Map a file to a top-level component name (first path segment or stem)."""
    parts = file_path.split(os.sep)
    if len(parts) >= 2 and not file_path.startswith("."):
        return parts[0]
    stem = os.path.splitext(os.path.basename(file_path))[0]
    return stem or file_path


def _match_component(module_str: str, components):
    """Return the component a dependency string most likely belongs to."""
    base = module_str.split(".")[0].replace("-", "_").replace("/", ".")
    best = None
    best_score = 0
    for comp in components:
        cnorm = comp.replace("-", "_").replace("/", ".")
        if cnorm in base or base in cnorm:
            score = min(len(cnorm), len(base))
            if score > best_score:
                best_score = score
                best = comp
    return best


def build_graph(scan_results):
    """scan_results: list of (rel_path, language). Return components + edges."""
    comp_of_file = {}
    for rel, lang in scan_results:
        comp_of_file[rel] = _component_for(rel)

    components = sorted(set(comp_of_file.values()))

    edges = {}  # (src, dst) -> weight
    for rel, lang in scan_results:
        src = comp_of_file[rel]
        content = None  # read below
        # re-read is done in cli; here we expect deps passed separately

    return components, edges


def build_from_deps(comp_of_file, deps_by_file, components):
    """deps_by_file: {rel_path: set(module_strings)}"""
    edges = {}
    file_to_comp = {f: comp_of_file[f] for f in comp_of_file}
    for rel, deps in deps_by_file.items():
        src = file_to_comp[rel]
        for d in deps:
            dst = _match_component(d, components)
            if dst is None or dst == src:
                continue
            key = (src, dst)
            edges[key] = edges.get(key, 0) + 1
    return edges


def score_components(components, edges):
    """Rank components by total degree (importance)."""
    degree = {c: 0 for c in components}
    for (a, b), w in edges.items():
        degree[a] += w
        degree[b] += w
    return sorted(components, key=lambda c: degree.get(c, 0), reverse=True)
