"""Per-language import/dependency extraction (stdlib only)."""

import ast
import re


# strip trailing comments from a line
def _strip_comment(line):
    if "//" in line:
        line = line.split("//")[0]
    if "#" in line and not line.rstrip().endswith('"'):
        line = line.split("#")[0]
    return line


RULES = {
    "python": [
        (re.compile(r"^\s*from\s+([\w.]+)\s+import\b"), "from"),
        (re.compile(r"^\s*import\s+([\w.,\s]+)"), "import"),
    ],
    "go": [
        (re.compile(r'"([a-zA-Z0-9_\-./]+)"'), "str"),
    ],
    "javascript": [
        (re.compile(r"from\s+['\"]([^'\"]+)['\"]"), "from"),
        (re.compile(r"require\s*\(\s*['\"]([^'\"]+)['\"]"), "require"),
        (re.compile(r"import\s*\(\s*['\"]([^'\"]+)['\"]"), "import"),
    ],
    "typescript": [
        (re.compile(r"from\s+['\"]([^'\"]+)['\"]"), "from"),
        (re.compile(r"import\s*\(\s*['\"]([^'\"]+)['\"]"), "import"),
    ],
    "java": [
        (re.compile(r"^\s*import\s+([\w.*]+);"), "import"),
    ],
    "kotlin": [
        (re.compile(r"^\s*import\s+([\w.*]+)"), "import"),
    ],
    "swift": [
        (re.compile(r"^\s*import\s+([A-Za-z0-9_.]+)"), "import"),
    ],
    "dart": [
        (re.compile(r"^\s*import\s+['\"]([^'\"]+)['\"]"), "import"),
    ],
    "rust": [
        (re.compile(r"^\s*use\s+([a-zA-Z0-9_:]+)"), "use"),
    ],
    "ruby": [
        (re.compile(r"^\s*require\s+['\"]([^'\"]+)['\"]"), "require"),
        (re.compile(r"^\s*require_relative\s+['\"]([^'\"]+)['\"]"), "require"),
    ],
    "php": [
        (re.compile(r"^\s*use\s+([A-Za-z0-9_\\]+);"), "use"),
    ],
    "c": [
        (re.compile(r'#include\s*[<"]([^>"]+)'), "include"),
    ],
    "cpp": [
        (re.compile(r'#include\s*[<"]([^>"]+)'), "include"),
    ],
    "csharp": [
        (re.compile(r"^\s*using\s+([A-Za-z0-9_.]+);"), "using"),
    ],
}

# third-party / stdlib modules to ignore (not part of the "system" graph)
IGNORE_PREFIXES = {
    "python": {
        "os",
        "sys",
        "re",
        "json",
        "argparse",
        "pathlib",
        "collections",
        "typing",
        "datetime",
        "math",
        "functools",
        "itertools",
        "subprocess",
        "time",
        "random",
        "logging",
        "string",
        "io",
        "abc",
        "dataclasses",
        "enum",
        "hashlib",
        "tempfile",
        "shutil",
        "glob",
        "urllib",
        "http",
        "unittest",
        "pytest",
        "socket",
        "threading",
        "asyncio",
    },
    "java": {
        "java",
        "javax",
        "org",
        "junit",
        "lombok",
        "org.springframework",
    },
    "go": {
        "fmt",
        "errors",
        "strings",
        "net",
        "http",
        "os",
        "io",
        "bytes",
        "time",
        "context",
        "sync",
        "encoding",
        "log",
        "sort",
        "math",
        "regexp",
        "strconv",
        "unicode",
        "path",
        "runtime",
    },
    "rust": {
        "std",
        "core",
        "alloc",
    },
    "c": {"stdio", "stdlib", "string", "math", "unistd", "stdint", "windows"},
    "cpp": {"iostream", "string", "vector", "map", "memory", "algorithm"},
    "kotlin": {"kotlin", "java", "javax", "android"},
    "swift": {"Foundation", "UIKit", "SwiftUI", "Combine", "CoreData", "Dispatch"},
    "dart": {"dart", "package"},
    "php": {"Illuminate"},
    "csharp": {
        "System",
        "Microsoft",
        "System.Collections",
        "System.Linq",
        "System.Text",
        "System.Threading",
        "System.IO",
        "System.Net",
        "System.Data",
        "System.Diagnostics",
    },
}


_JS_IMPORT_PATTERNS = (
    re.compile(
        r"""(?:\bimport|\bexport)\s+(?:[^;'"]*?\bfrom\s+)?['"]([^'"]+)['"]""",
        re.S,
    ),
    re.compile(r"""\brequire\s*\(\s*['"]([^'"]+)['"]\s*\)"""),
    re.compile(r"""\bimport\s*\(\s*['"]([^'"]+)['"]\s*\)"""),
)


def extract_import_specs(language, content):
    """Return raw import specifiers, preserving relative paths and submodules."""
    if language == "python":
        return _python_import_specs(content)
    if language in ("javascript", "typescript"):
        return _js_import_specs(content)
    if language == "go":
        return _go_import_specs(content)
    return sorted(extract_imports(language, content))


def _python_import_specs(content):
    try:
        tree = ast.parse(content)
    except (SyntaxError, ValueError):
        return _python_regex_specs(content)
    specs = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                specs.append(alias.name)
        elif isinstance(node, ast.ImportFrom):
            prefix = "." * (node.level or 0) + (node.module or "")
            if prefix:
                specs.append(prefix)
            for alias in node.names:
                if alias.name == "*":
                    continue
                if prefix:
                    sep = "" if prefix.endswith(".") else "."
                    specs.append(prefix + sep + alias.name)
                else:
                    specs.append(alias.name)
    return specs


def _python_regex_specs(content):
    specs = []
    for line in content.splitlines():
        line = _strip_comment(line).strip()
        m = re.match(r"from\s+(\.*[\w.]*)\s+import\s+(.+)", line)
        if m:
            base, names = m.group(1), m.group(2)
            specs.append(base)
            sep = "" if base.endswith(".") else "."
            for name in names.strip("() ").split(","):
                name = name.strip().split(" as ")[0].strip()
                if name and name != "*":
                    specs.append(base + sep + name)
            continue
        m = re.match(r"import\s+(.+)", line)
        if m:
            for name in m.group(1).split(","):
                name = name.strip().split(" as ")[0].strip()
                if name:
                    specs.append(name)
    return specs


def _js_import_specs(content):
    specs = []
    seen = set()
    for pattern in _JS_IMPORT_PATTERNS:
        for spec in pattern.findall(content):
            if spec not in seen:
                seen.add(spec)
                specs.append(spec)
    return specs


def _go_import_specs(content):
    content = re.sub(r"//[^\n]*", "", content)
    specs = []
    seen = set()

    def _add(raw):
        if raw and raw not in seen:
            seen.add(raw)
            specs.append(raw)

    for block in re.findall(r"import\s*\((.*?)\)", content, re.S):
        for quoted in re.findall(r'"([^"]+)"|`([^`]+)`', block):
            _add(quoted[0] or quoted[1])
    rest = re.sub(r"import\s*\(.*?\)", "", content, flags=re.S)
    pattern = re.compile(r'import\s+(?:[A-Za-z_.][\w.]*\s+)?(?:"([^"]+)"|`([^`]+)`)')
    for m in pattern.finditer(rest):
        _add(m.group(1) or m.group(2))
    return specs


def extract_imports(language: str, content: str):
    """Return a set of module-like strings this file depends on."""
    deps = set()
    rules = RULES.get(language, [])
    seen_raw = set()
    for line in content.splitlines():
        line = _strip_comment(line)
        for pattern, kind in rules:
            if kind == "str":
                matches = pattern.findall(line)
                for raw in matches:
                    if raw in seen_raw:
                        continue
                    seen_raw.add(raw)
                    _add_dep(deps, raw, language, kind)
            else:
                m = pattern.search(line)
                if m:
                    raw = m.group(1).strip()
                    if raw in seen_raw:
                        continue
                    seen_raw.add(raw)
                    _add_dep(deps, raw, language, kind)
    return deps


def _add_dep(deps, raw, language, kind):
    """Normalize a raw import string and add to deps, filtering stdlib/third-party."""
    if raw.startswith(".") or raw.startswith("/") or raw.startswith("<"):
        return
    # python supports comma-separated imports: "import a, b, c"
    if language == "python" and "," in raw:
        for part in raw.split(","):
            _add_dep(deps, part.strip(), language, kind)
        return
    if language in ("csharp", "java", "kotlin") and kind == "using":
        first = raw.split(".")[0]
    elif language == "c" and kind == "include":
        first = raw.split("/")[0].split(".")[0]
    else:
        # drop aliases, star-imports, submodules
        raw = raw.split(" as ")[0].split("/*")[0]
        first = raw.replace("\\", ".").split(".")[0].split("/")[0].split(":")[0]
    if not first:
        return
    ignored = IGNORE_PREFIXES.get(language, set())
    for i in ignored:
        if first == i or first.startswith(i + "."):
            return
    deps.add(first)
