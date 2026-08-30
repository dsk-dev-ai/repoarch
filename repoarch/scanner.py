"""File scanning and classification."""

import os

SKIP_DIRS = {
    ".git", ".hg", ".svn", "__pycache__", "node_modules",
    "venv", ".venv", "env", "dist", "build", ".mypy_cache",
    ".pytest_cache", ".tox", ".idea", ".vscode", "target",
    "vendor", ".next", ".nuxt", "coverage", ".cache", "out",
}

LANG_BY_EXT = {
    ".py": "python",
    ".go": "go",
    ".js": "javascript",
    ".jsx": "javascript",
    ".mjs": "javascript",
    ".cjs": "javascript",
    ".ts": "typescript",
    ".tsx": "typescript",
    ".java": "java",
    ".rs": "rust",
    ".rb": "ruby",
    ".php": "php",
    ".c": "c",
    ".cpp": "cpp",
    ".h": "c",
    ".hpp": "cpp",
    ".cs": "csharp",
    ".kt": "kotlin",
    ".kts": "kotlin",
    ".swift": "swift",
    ".dart": "dart",
}

IGNORE_FILE_NAMES = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "go.sum", "Cargo.lock"}


def scan(path: str, exclude=None, include_langs=None):
    """Return (file_path, language) tuples for source files under path.

    exclude: iterable of glob-style path substrings/patterns to skip.
    include_langs: optional set of language names to restrict to.
    """
    results = []
    root = os.path.abspath(path)
    exclude = [e.rstrip("/") for e in (exclude or [])]

    def _excluded(rel):
        for pat in exclude:
            if pat in rel or rel.startswith(pat):
                return True
        return False

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            if fn in IGNORE_FILE_NAMES:
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            if _excluded(rel):
                continue
            ext = os.path.splitext(fn)[1].lower()
            lang = LANG_BY_EXT.get(ext)
            if lang is None:
                continue
            if include_langs and lang not in include_langs:
                continue
            results.append((rel, lang))
    return results
