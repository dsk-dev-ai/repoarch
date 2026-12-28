"""repoarch command-line interface."""

import argparse
import json
import os
import sys
import webbrowser
from pathlib import Path

from . import __version__
from .arch import build_architecture
from .config import find_config_file, parse_config_file
from .graph import score_components
from .metrics import compute_metrics
from .render import to_dot_graph, write_outputs
from .scanner import LANG_BY_EXT, scan


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="repoarch",
        description="Turn any codebase into beautiful architecture diagrams — "
        "zero dependencies, no AI, no server, runs on any laptop.",
    )
    parser.add_argument(
        "path",
        nargs="?",
        default=".",
        help="path to the codebase to analyze (default: current dir)",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=".",
        help="directory to write architecture.html and architecture.mmd (default: .)",
    )
    parser.add_argument(
        "--name", default=None, help="custom diagram title (default: directory name)"
    )
    parser.add_argument(
        "--min-degree",
        type=int,
        default=None,
        help="drop components with degree below this (declutter, default 0)",
    )
    parser.add_argument(
        "-x",
        "--exclude",
        action="append",
        default=[],
        help="path(s) to exclude (repeatable), e.g. -x tests -x docs",
    )
    parser.add_argument(
        "--lang",
        dest="include_langs",
        action="append",
        metavar="LANG",
        help="only include these languages (repeatable), e.g. --lang python --lang go",
    )
    parser.add_argument(
        "--json",
        dest="emit_json",
        action="store_true",
        help="also write architecture.json with component/edge metadata",
    )
    parser.add_argument(
        "-d",
        "--direction",
        default="LR",
        choices=["LR", "TB", "RL", "BT"],
        help="diagram flow direction (default: LR)",
    )
    parser.add_argument(
        "--format",
        dest="fmt",
        default="all",
        choices=["all", "html", "mmd", "json", "dot"],
        help="which outputs to write (default: all)",
    )
    parser.add_argument(
        "-c",
        "--config",
        default=None,
        metavar="FILE",
        help="path to a .repoarch config file (default: auto-detect)",
    )
    parser.add_argument(
        "--no-gitignore",
        dest="use_gitignore",
        action="store_false",
        default=True,
        help="do not honor .gitignore files during scan",
    )
    parser.add_argument(
        "--open",
        dest="open_html",
        action="store_true",
        help="open the generated HTML diagram in your browser",
    )
    parser.add_argument(
        "--version", action="version", version=f"repoarch {__version__}"
    )
    args = parser.parse_args(argv)

    base = os.path.abspath(args.path)
    if not os.path.isdir(base):
        parser.error(f"not a directory: {base}")

    # Load config file (explicit path, else auto-detect from target dir)
    cfg_file = args.config or find_config_file(base)
    cfg = parse_config_file(cfg_file)
    if cfg_file:
        print(f"⚙️  Using config: {cfg_file}")

    # Merge config + CLI args (CLI args take precedence when set)
    exclude = list(args.exclude) or cfg.get("exclude", [])
    cli_langs = args.include_langs or cfg.get("include_langs", [])
    min_degree = (
        args.min_degree if args.min_degree is not None else cfg.get("min_degree", 0)
    )
    name_override = args.name or cfg.get("name")

    known_langs = set(LANG_BY_EXT.values())
    include = None
    if cli_langs:
        include = set()
        for l in cli_langs:
            l = l.lower()
            if l not in known_langs:
                parser.error(
                    f"unknown language: {l!r} (supported: {', '.join(sorted(known_langs))})"
                )
            include.add(l)

    print(f"🔍 Scanning {base} ...")
    scan_results = scan(
        base, exclude=exclude, include_langs=include, use_gitignore=args.use_gitignore
    )
    if not scan_results:
        print("No supported source files found.")
        return 1
    print(
        f"   Found {len(scan_results)} supported source files"
        + (f" ({', '.join(sorted(include))})" if include else "")
    )

    components, edges = build_architecture(base, scan_results)
    components = score_components(components, edges)

    if min_degree:
        degree = {}
        for (a, b), w in edges.items():
            degree[a] = degree.get(a, 0) + w
            degree[b] = degree.get(b, 0) + w
        components = [c for c in components if degree.get(c, 0) >= min_degree]
        kept = set(components)
        edges = {
            (a, b): w
            for (a, b), w in edges.items()
            if a in kept and b in kept
        }

    if args.open_html and args.fmt not in ("all", "html"):
        parser.error("--open requires HTML output (use --format html or all)")

    title = name_override or os.path.basename(base) or "architecture"
    out_dir = os.path.abspath(args.output)
    mmd_path, html_path = write_outputs(
        components,
        edges,
        out_dir,
        title,
        args.direction,
        emit_html=args.fmt in ("all", "html"),
        emit_mmd=args.fmt in ("all", "mmd"),
    )

    written = [p for p in (html_path, mmd_path) if p]

    if args.fmt in ("dot", "all"):
        dot_path = os.path.join(out_dir, "architecture.dot")
        with open(dot_path, "w") as f:
            f.write(to_dot_graph(components, edges, args.direction))
        written.append(dot_path)

    metrics = compute_metrics(components, edges)

    if args.emit_json or args.fmt in ("json", "all"):
        degree = metrics["degree"]
        edge_list = [
            {"source": a, "target": b, "weight": w}
            for (a, b), w in sorted(edges.items())
        ]
        meta = {
            "tool": "repoarch",
            "version": __version__,
            "title": title,
            "components": [{"name": c, "degree": degree.get(c, 0)} for c in components],
            "edges": edge_list,
            "metrics": {k: v for k, v in metrics.items() if k != "degree"},
        }
        json_path = os.path.join(out_dir, "architecture.json")
        with open(json_path, "w") as f:
            json.dump(meta, f, indent=2)
        written.append(json_path)
        print(f"   JSON   -> {json_path}")

    # metrics summary
    top = metrics["top_components"]
    top_names = ", ".join(t["name"] for t in top[:3]) or "-"
    print("✅ Diagram written to:")
    for p in written:
        print(f"   · {p}")
    print(
        f"   ({len(components)} components, {len(edges)} relationships, "
        f"density={metrics['density']})"
    )
    print(f"   Core: {top_names}")

    if args.open_html and html_path:
        webbrowser.open(Path(html_path).resolve().as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
