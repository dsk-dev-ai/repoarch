# Contributing to repoarch

Thanks for wanting to help! `repoarch` is a local-first, zero-dependency architecture mapping tool — that's its superpower. Please keep changes aligned with that spirit.

## Getting started

```bash
git clone https://github.com/dsk-dev-ai/repoarch.git
cd repoarch
python -m pytest
```

No third-party dependencies, no virtualenv required — pure Python stdlib.

## How to contribute

1. **Open an issue** first for any bug or feature so we can discuss the approach.
2. **Fork** the repo and create a branch: `git checkout -b feat/my-change`.
3. **Write or update tests** in `tests/` — every change should be covered.
4. **Run the tests**: `python -m pytest` (all must pass).
5. Commit with a clear, conventional message (e.g. `feat: ...`, `fix: ...`, `docs: ...`).
6. Open a **pull request** back to `main`.

## Guidelines

- **Zero new dependencies.** Prefer stdlib. If you must add one, start a discussion first.
- New language support is a single entry in `repoarch/parser.py` — include sample fixture tests.
- Output must render from pure stdlib; Mermaid/HTML are emitted, never imported.
- Keep the CLI simple and composable; it should play well in scripts.
- Follow the existing code style in `repoarch/`.

## Project structure

```
repoarch/
  cli.py       # command-line entry point
  scanner.py   # file walking + gitignore handling
  parser.py    # per-language import/require extraction
  graph.py     # component grouping + scoring
  metrics.py   # graph metrics (density, degree, core)
  config.py    # .repoarch config file support
  render.py    # Mermaid + self-contained HTML output
tests/         # pytest suite
```

## Questions?

Open an issue tagged `question`, or reach out via [GitHub Discussions](https://github.com/dsk-dev-ai/repoarch/discussions) if enabled.
