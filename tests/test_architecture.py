import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from repoarch.arch import build_architecture
from repoarch.cli import main
from repoarch.render import to_html, to_mermaid_graph
from repoarch.scanner import scan


def _write(root, rel, text):
    full = os.path.join(str(root), rel.replace("/", os.sep))
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w", encoding="utf-8") as f:
        f.write(text)


def test_python_src_layout_relative_imports(tmp_path):
    _write(tmp_path, "src/pkg/__init__.py", "")
    _write(tmp_path, "src/pkg/sessions.py", "from .models import Model\n")
    _write(tmp_path, "src/pkg/models.py", "from .utils import helper\n")
    _write(tmp_path, "src/pkg/utils.py", "def helper():\n    pass\n")
    _write(tmp_path, "tests/test_pkg.py", "from pkg import sessions\n")

    components, edges = build_architecture(str(tmp_path), scan(str(tmp_path)))

    assert {"pkg", "sessions", "models", "utils", "tests"} <= set(components)
    assert ("sessions", "models") in edges
    assert ("models", "utils") in edges
    assert ("tests", "sessions") in edges
    assert "src" not in components


def test_js_relative_imports(tmp_path):
    _write(tmp_path, "lib/express.js", "const app = require('./application');\n")
    _write(tmp_path, "lib/application.js", "const router = require('./router');\n")
    _write(tmp_path, "lib/router/index.js", "module.exports = {};\n")
    _write(tmp_path, "test/app.test.js", "require('../lib/express');\n")

    components, edges = build_architecture(str(tmp_path), scan(str(tmp_path)))

    assert {"express", "application", "router", "test"} <= set(components)
    assert ("express", "application") in edges
    assert ("application", "router") in edges
    assert ("test", "express") in edges


def test_go_module_imports(tmp_path):
    _write(tmp_path, "go.mod", "module example.com/demo\n\ngo 1.22\n")
    _write(tmp_path, "main.go", "package main\n\nfunc main() {}\n")
    _write(
        tmp_path,
        "cmd/app/main.go",
        'package main\n\nimport "example.com/demo/internal/server"\n\nfunc main() { server.Run() }\n',
    )
    _write(
        tmp_path,
        "internal/server/server.go",
        'package server\n\nimport "example.com/demo/internal/store"\n\nfunc Run() { store.Open() }\n',
    )
    _write(tmp_path, "internal/store/store.go", "package store\n\nfunc Open() {}\n")

    components, edges = build_architecture(str(tmp_path), scan(str(tmp_path)))

    assert {"demo", "cmd/app", "internal/server", "internal/store"} <= set(
        components
    )
    assert ("cmd/app", "internal/server") in edges
    assert ("internal/server", "internal/store") in edges


def test_html_is_offline_and_self_contained():
    page = to_html(["web"], {("web", "db"): 2}, "flowchart LR\n    n0 --> n1", "demo")
    assert "cdn.jsdelivr" not in page
    assert "<script src=" not in page
    assert "mermaid" in page
    assert "100% offline" in page


def test_mermaid_ids_are_safe_and_labels_escaped():
    graph = to_mermaid_graph(["a-b", "a_b", 'x"y'], {("a-b", "a_b"): 2})
    assert 'n0["a-b"]' in graph
    assert 'n1["a_b"]' in graph
    assert 'n2["x&quot;y"]' in graph
    assert "n0 -->|2| n1" in graph


def test_cli_format_only_writes_requested_output(tmp_path):
    _write(tmp_path, "app.py", "import db\n")
    _write(tmp_path, "db.py", "\n")
    out = os.path.join(str(tmp_path), "out")

    assert main([str(tmp_path), "-o", out, "--format", "json"]) == 0
    assert os.path.isfile(os.path.join(out, "architecture.json"))
    assert not os.path.exists(os.path.join(out, "architecture.html"))
    assert not os.path.exists(os.path.join(out, "architecture.mmd"))
    assert not os.path.exists(os.path.join(out, "architecture.dot"))
    with open(os.path.join(out, "architecture.json"), encoding="utf-8") as f:
        meta = json.load(f)
    assert "components" in meta and "edges" in meta
