import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from repoarch.graph import _component_for, build_from_deps
from repoarch.parser import extract_imports


def test_extract_python_from():
    deps = extract_imports("python", "from web.app import create_app\n")
    assert "web" in deps


def test_extract_python_import():
    deps = extract_imports("python", "import os\nimport json\nimport web.routes\n")
    assert "os" not in deps  # stdlib filtered
    assert "web" in deps
    assert "json" not in deps


def test_extract_multiline_import():
    deps = extract_imports("python", "import web, db, core\n")
    assert {"web", "db", "core"} <= deps


def test_component_for_dir():
    assert _component_for("web/app.py") == "web"
    assert _component_for("main.py") == "main"


def test_build_from_deps():
    comp_of_file = {"web/app.py": "web", "db/conn.py": "db", "main.py": "main"}
    deps = {"web/app.py": {"db"}, "db/conn.py": {"config"}}
    components = ["web", "db", "main", "config"]
    edges = build_from_deps(comp_of_file, deps, components)
    assert ("web", "db") in edges
    assert ("db", "config") in edges


def test_self_dep_ignored():
    comp_of_file = {"web/app.py": "web"}
    deps = {"web/app.py": {"web"}}
    edges = build_from_deps(comp_of_file, deps, ["web"])
    assert edges == {}


def test_scan_exclude():
    import os
    import tempfile

    from repoarch.scanner import scan

    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "a.py"), "w").write("")
        open(os.path.join(d, "b.go"), "w").write("")
        open(os.path.join(d, "c.js"), "w").write("")
        res = scan(d, exclude=["c.js"])
        langs = {l for _, l in res}
        assert "javascript" not in langs


def test_scan_gitignore():
    import os
    import tempfile

    from repoarch.scanner import scan

    with tempfile.TemporaryDirectory() as d:
        open(os.path.join(d, "keep.py"), "w").write("")
        open(os.path.join(d, "skip.go"), "w").write("")
        with open(os.path.join(d, ".gitignore"), "w") as f:
            f.write("skip.go\n")
        res = scan(d)
        files = [r for r, _ in res]
        assert "keep.py" in files
        assert "skip.go" not in files
        # with gitignore disabled it appears again
        res2 = scan(d, use_gitignore=False)
        files2 = [r for r, _ in res2]
        assert "skip.go" in files2
