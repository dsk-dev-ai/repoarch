"""repoarch command-line interface."""

import argparse
import os
import sys

from . import __version__
from .scanner import scan
from .parser import extract_imports
from .graph import build_graph, build_from_deps, score_components, _component_for
from .render import write_outputs


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="repoarch",
        description="Turn any codebase into beautiful architecture diagrams — "
                    "zero dependencies, no AI, no server, runs on any laptop.",
    )
    parser.add_argument("path", nargs="?", default=".",
                        help="path to the codebase to analyze (default: current dir)")
    parser.add_argument("-o", "--output", default=".",
                        help="directory to write architecture.html and architecture.mmd (default: .)")
    parser.add_argument("--name", default=None,
                        help="custom diagram title (default: directory name)")
    parser.add_argument("--min-degree", type=int, default=0,
                        help="drop components with degree below this (declutter, default 0)")
    parser.add_argument("--version", action="version", version=f"repoarch {__version__}")
    args = parser.parse_args(argv)

    base = os.path.abspath(args.path)
    if not os.path.isdir(base):
        parser.error(f"not a directory: {base}")

    print(f"🔍 Scanning {base} ...")
    scan_results = scan(base)
    if not scan_results:
        print("No supported source files found.")
        return 1
    print(f"   Found {len(scan_results)} supported source files")

    # per-file component + deps
    comp_of_file = {rel: _component_for(rel) for rel, _ in scan_results}
    deps_by_file = {}
    for rel, lang in scan_results:
        full = os.path.join(base, rel)
        try:
            with open(full, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except OSError:
            content = ""
        deps_by_file[rel] = extract_imports(lang, content)

    components = set(comp_of_file.values())
    edges = build_from_deps(comp_of_file, deps_by_file, components)
    components = score_components(components, edges)

    if args.min_degree:
        keep = {c for c in components if sum(edges.get((a, c), 0) + edges.get((c, b), 0) for a, b in []) }
        # recompute degree properly
        degree = {}
        for (a, b), w in edges.items():
            degree[a] = degree.get(a, 0) + w
            degree[b] = degree.get(b, 0) + w
        components = [c for c in components if degree.get(c, 0) >= args.min_degree]

    title = args.name or os.path.basename(base) or "architecture"
    mmd_path, html_path = write_outputs(components, edges, os.path.abspath(args.output), title)

    print(f"✅ Diagram written to:")
    print(f"   HTML   -> {html_path}")
    print(f"   Mermaid-> {mmd_path}")
    print(f"   ({len(components)} components, {len(edges)} relationships)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
