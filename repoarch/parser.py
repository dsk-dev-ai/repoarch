"""Per-language import/dependency extraction using regex (stdlib only)."""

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
