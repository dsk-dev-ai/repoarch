"""File scanning and classification."""

import fnmatch
import os

SKIP_DIRS = {
    ".git",
    ".hg",
    ".svn",
    "__pycache__",
    "node_modules",
    "venv",
    ".venv",
    "env",
    "dist",
    "build",
    ".mypy_cache",
    ".pytest_cache",
    ".tox",
    ".idea",
    ".vscode",
    "target",
    "vendor",
    ".next",
    ".nuxt",
    "coverage",
    ".cache",
    "out",
    "testdata",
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

IGNORE_FILE_NAMES = {
    "package-lock.json",
    "yarn.lock",
    "pnpm-lock.yaml",
    "go.sum",
    "Cargo.lock",
}


def _load_gitignore(path):
    """Return list of gitignore patterns from path (if it exists)."""
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as f:
            return [
                ln.strip() for ln in f if ln.strip() and not ln.lstrip().startswith("#")
            ]
    except OSError:
        return []


def _matches_gitignore(rel, patterns):
    """Check if a relative path matches a set of gitignore-style patterns."""
    for pat in patterns:
        if pat.startswith("/"):
            candidate = pat.lstrip("/")
            if fnmatch.fnmatch(rel, candidate) or rel.startswith(candidate):
                return True
        elif pat.endswith("/"):
            if rel == pat.rstrip("/") or rel.startswith(pat):
                return True
        elif pat.startswith("*"):
            if fnmatch.fnmatch(rel, pat) or fnmatch.fnmatch(
                os.path.basename(rel), pat.lstrip("*").lstrip("/")
            ):
                return True
        else:
            if fnmatch.fnmatch(os.path.basename(rel), pat) or fnmatch.fnmatch(rel, pat):
                return True
    return False


def scan(path: str, exclude=None, include_langs=None, use_gitignore=True):
    """Return (file_path, language) tuples for source files under path.

    exclude: iterable of glob-style path substrings/patterns to skip.
    include_langs: optional set of language names to restrict to.
    use_gitignore: honor .gitignore files (if any) like git would.
    """
    results = []
    root = os.path.abspath(path)
    exclude = [e.rstrip("/") for e in (exclude or [])]

    gitignore_patterns = []
    if use_gitignore:
        gitignore_path = os.path.join(root, ".gitignore")
        if os.path.isfile(gitignore_path):
            gitignore_patterns = _load_gitignore(gitignore_path)

    def _excluded(rel):
        for pat in exclude:
            if pat in rel or rel.startswith(pat):
                return True
        if gitignore_patterns and _matches_gitignore(rel, gitignore_patterns):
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
