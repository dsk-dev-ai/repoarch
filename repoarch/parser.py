"""Per-language import/dependency extraction using regex (stdlib only)."""

import re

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
        (re.compile(r"^\s*import\s+([\w.]+);"), "import"),
    ],
    "rust": [
        (re.compile(r"^\s*use\s+([a-zA-Z0-9_:]+)"), "use"),
    ],
    "ruby": [
        (re.compile(r"^\s*require\s+['\"]([^'\"]+)['\"]"), "require"),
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
    "python": {"os", "sys", "re", "json", "argparse", "pathlib", "collections",
               "typing", "datetime", "math", "functools", "itertools", "subprocess",
               "time", "random", "logging", "string", "io", "abc", "dataclasses",
               "enum", "hashlib", "tempfile", "shutil", "glob", "urllib", "http",
               "unittest", "pytest", "socket", "threading", "asyncio"},
}


def extract_imports(language: str, content: str):
    """Return a set of module-like strings this file depends on."""
    deps = set()
    rules = RULES.get(language, [])
    for line in content.splitlines():
        for pattern, kind in rules:
            if kind == "str":
                for m in pattern.findall(line):
                    deps.add(m)
            else:
                m = pattern.search(line)
                if m:
                    raw = m.group(1).strip()
                    if kind == "import" and language == "python":
                        for part in raw.split(","):
                            part = part.strip().split(" as ")[0].split(".")[0]
                            if part:
                                deps.add(part)
                    else:
                        first = raw.split(".")[0].split("/")[0].split(":")[0]
                        if first:
                            deps.add(first)
    # drop stdlib/third-party
    ignored = IGNORE_PREFIXES.get(language, set())
    return {d for d in deps if d not in ignored and not d.startswith(".") and not d.startswith("/")}
