"""Package-aware architecture graph builder."""

import os
import posixpath
import re

from .graph import _component_for, _match_component
from .parser import extract_import_specs, extract_imports

SOURCE_ROOTS = ("src", "lib", "app", "source")
JS_LANGS = ("javascript", "typescript")
JS_EXTS = (".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx")
NON_SOURCE_TOP = {
    "test",
    "tests",
    "docs",
    "doc",
    "docs_src",
    "example",
    "examples",
    "sample",
    "samples",
    "demo",
    "demos",
    "benchmark",
    "benchmarks",
    "script",
    "scripts",
    "tool",
    "tools",
    "fixture",
    "fixtures",
    "testdata",
}


def _read(base, rel):
    try:
        full = os.path.join(base, rel.replace("/", os.sep))
        with open(full, "r", encoding="utf-8", errors="ignore") as f:
            return f.read()
    except OSError:
        return ""


def _strip_source_root(rel):
    parts = rel.split("/")
    if len(parts) > 1 and parts[0] in SOURCE_ROOTS:
        return "/".join(parts[1:])
    return rel


def _python_pkg_root(base, rel):
    cur = posixpath.dirname(rel)
    root = None
    while cur:
        init = os.path.join(base, *cur.split("/"), "__init__.py")
        if not os.path.isfile(init):
            break
        root = cur
        parent = posixpath.dirname(cur)
        if parent == cur:
            break
        cur = parent
    return root


def _python_component_and_module(base, rel):
    comp, module = _python_component_and_module_raw(base, rel)
    top = rel.split("/")[0]
    if "/" in rel and top in NON_SOURCE_TOP:
        comp = top
    return comp, module


def _python_component_and_module_raw(base, rel):
    pkg = _python_pkg_root(base, rel)
    stem = posixpath.splitext(posixpath.basename(rel))[0]
    if pkg:
        sub = rel[len(pkg) + 1 :] if len(rel) > len(pkg) else ""
        parent_dir = posixpath.dirname(sub)
        if parent_dir:
            comp = parent_dir.split("/")[0]
        elif stem == "__init__":
            comp = posixpath.basename(pkg)
        else:
            comp = stem
        pkg_parent = posixpath.dirname(pkg)
        mod_rel = rel[len(pkg_parent) + 1 :] if pkg_parent else rel
        module = posixpath.splitext(mod_rel)[0].replace("/", ".")
        if module.endswith(".__init__"):
            module = module[: -len(".__init__")]
        return comp, module
    rel2 = _strip_source_root(rel)
    parent_dir = posixpath.dirname(rel2)
    if parent_dir:
        comp = parent_dir.split("/")[0]
    else:
        comp = stem
    module = posixpath.splitext(rel2)[0].replace("/", ".")
    return comp, module


def _module_variants(rel, module):
    variants = {module}
    full = posixpath.splitext(rel)[0].replace("/", ".")
    if full.endswith(".__init__"):
        full = full[: -len(".__init__")]
    variants.add(full)
    if full.startswith("src."):
        variants.add(full[4:])
    return {v for v in variants if v}


def _resolve_python_spec(spec, module):
    if not spec:
        return ""
    if not spec.startswith("."):
        return spec
    level = len(spec) - len(spec.lstrip("."))
    rest = spec[level:]
    parts = module.split(".")[:-1]
    drop = level - 1
    if drop > 0:
        base = parts[: len(parts) - drop] if drop < len(parts) else []
    else:
        base = parts
    if rest:
        return ".".join(base + [rest])
    return ".".join(base)


def _lookup_module(full, module_map):
    if not full:
        return set()
    parts = full.split(".")
    for i in range(len(parts), 0, -1):
        cand = ".".join(parts[:i])
        if cand in module_map:
            return set(module_map[cand])
    return set()


def _js_component(rel):
    rel2 = _strip_source_root(rel)
    parent = posixpath.dirname(rel2)
    if parent:
        return parent.split("/")[0]
    return posixpath.splitext(posixpath.basename(rel2))[0]


def _strip_js_ext(path):
    for ext in JS_EXTS:
        if path.endswith(ext):
            return path[: -len(ext)]
    return path


def _js_lookup_keys(path):
    path = posixpath.normpath(path)
    if path in (".", ""):
        return []
    keys = [path]
    if path.endswith("/index"):
        keys.append(path[: -len("/index")])
    return keys


def _resolve_js_spec(spec, rel, file_map):
    if spec.startswith("."):
        candidates = [posixpath.normpath(posixpath.join(posixpath.dirname(rel), spec))]
    elif spec.startswith("/"):
        candidates = [posixpath.normpath(spec.lstrip("/"))]
    else:
        raw = posixpath.normpath(spec)
        candidates = [raw]
        stripped = _strip_source_root(raw)
        if stripped != raw:
            candidates.append(stripped)
    out = set()
    for cand in candidates:
        if not cand or cand == ".." or cand.startswith("../"):
            continue
        stem = _strip_js_ext(cand)
        for key in _js_lookup_keys(stem):
            if key in file_map:
                out |= file_map[key]
        if out:
            return out
    return out


def _go_read_module(base):
    path = os.path.join(base, "go.mod")
    if not os.path.isfile(path):
        return None
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
    except OSError:
        return None
    m = re.search(r"(?m)^\s*module\s+(\S+)", text)
    return m.group(1).strip().rstrip("/") if m else None


def _go_root_component(base, module):
    if module:
        return module.split("/")[-1]
    try:
        names = sorted(os.listdir(base))
    except OSError:
        names = []
    for name in names:
        if not name.endswith(".go"):
            continue
        text = _read(base, name)
        m = re.search(r"(?m)^\s*package\s+([A-Za-z_]\w*)", text)
        if m:
            return m.group(1)
    return os.path.basename(base.rstrip(os.sep)) or "main"


def _go_component(rel, root_comp):
    parent = posixpath.dirname(rel)
    return parent if parent else root_comp


def _resolve_go_spec(spec, module, import_map, dir_map):
    if spec in import_map:
        return {import_map[spec]}
    if module:
        prefix = module + "/"
        if spec.startswith(prefix):
            rest = spec[len(prefix) :]
            parts = rest.split("/")
            for i in range(len(parts), 0, -1):
                cand = "/".join(parts[:i])
                if cand in dir_map:
                    return {dir_map[cand]}
        return set()
    matches = []
    for d, comp in dir_map.items():
        if d and (spec == d or spec.endswith("/" + d)):
            matches.append((len(d), comp))
    if matches:
        matches.sort(reverse=True)
        return {matches[0][1]}
    return set()


def build_architecture(base, scan_results):
    """Return (components, edges) using package-aware component grouping."""
    files = []
    for rel, lang in scan_results:
        rel = rel.replace(os.sep, "/")
        files.append((rel, lang, _read(base, rel)))

    comp_of = {}
    components = set()
    py_module_of = {}
    py_module_map = {}
    js_file_map = {}
    go_dir_map = {}
    go_langs = [lang for _, lang, _ in files if lang == "go"]
    go_module = _go_read_module(base) if go_langs else None
    go_root = _go_root_component(base, go_module) if go_langs else None

    for rel, lang, _ in files:
        if lang == "python":
            comp, module = _python_component_and_module(base, rel)
            py_module_of[rel] = module
            for variant in _module_variants(rel, module):
                py_module_map.setdefault(variant, set()).add(comp)
        elif lang in JS_LANGS:
            comp = _js_component(rel)
            raw = posixpath.splitext(rel)[0]
            stripped = posixpath.splitext(_strip_source_root(rel))[0]
            for path in {raw, stripped}:
                for key in _js_lookup_keys(path):
                    js_file_map.setdefault(key, set()).add(comp)
        elif lang == "go":
            comp = _go_component(rel, go_root)
            go_dir_map[posixpath.dirname(rel)] = comp
        else:
            comp = _component_for(rel)
        comp_of[rel] = comp
        components.add(comp)

    go_import_map = {}
    if go_module:
        for d, comp in go_dir_map.items():
            path = go_module + ("/" + d if d else "")
            go_import_map[path] = comp

    edges = {}
    for rel, lang, content in files:
        src = comp_of[rel]
        targets = set()
        if lang == "python":
            module = py_module_of[rel]
            for spec in extract_import_specs(lang, content):
                full = _resolve_python_spec(spec, module)
                targets |= _lookup_module(full, py_module_map)
        elif lang in JS_LANGS:
            for spec in extract_import_specs(lang, content):
                targets |= _resolve_js_spec(spec, rel, js_file_map)
        elif lang == "go":
            for spec in extract_import_specs(lang, content):
                targets |= _resolve_go_spec(spec, go_module, go_import_map, go_dir_map)
        else:
            for dep in extract_imports(lang, content):
                target = _match_component(dep, components)
                if target:
                    targets.add(target)
        for target in targets:
            if target != src:
                key = (src, target)
                edges[key] = edges.get(key, 0) + 1
    return sorted(components), edges
