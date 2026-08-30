# Changelog

All notable changes to repoarch are documented here.

## [1.0.0] — 2026
### Added
- **Stable 1.0.0 release.** All features from the v0.x line are now part of the
  production API: config files, output formats (HTML / Mermaid / DOT / JSON),
  graph metrics, 14-language support, gitignore-aware scanning, filter flags,
  rich interactive HTML viewer, and automated CI / PyPI publishing.
- CI badge, PyPI version badge, and documentation updates.

## [0.9.0] — 2026
### Added
- CI workflow (tests on Python 3.8–3.12 + CLI smoke test).
- `docs/` documentation and `.repoarch` example config.

## [0.8.0] — 2026
### Added
- Gitignore-aware scanning (`--no-gitignore` to disable).

## [0.7.0] — 2026
### Added
- `--format` flag (`html` / `mmd` / `json` / `dot` / `all`).
- Graphviz `architecture.dot` output.

## [0.6.0] — 2026
### Added
- Graph metrics: density, average degree, connected components, core components.
- Richer `architecture.json` metadata.

## [0.5.0] — 2026
### Added
- 14 languages (added Kotlin, Swift, Dart).
- Better parsing: aliases, star-imports, comment stripping, .NET/PHP ignores.

## [0.4.0] — 2026
### Added
- Rich HTML viewer: live Mermaid editing, fullscreen, theme toggle, .mmd download.
- Flow direction control (`-d`: LR / TB / RL / BT).

## [0.3.0] — 2026
### Added
- `.repoarch` config file support (`--config` / auto-detect).

## [0.2.0] — 2026
### Added
- `--exclude`, `--lang` filters.
- `--json` metadata output.

## [0.1.0] — 2026
### Added
- Initial release: scan codebase, produce Mermaid + HTML architecture diagrams.
- Zero dependencies, no AI, no server.
