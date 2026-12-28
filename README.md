<p align="center">
  <img src="https://img.shields.io/badge/dependencies-ZERO-22c55e?style=flat-square" alt="zero deps">
  <img src="https://img.shields.io/badge/no%20AI-local-green?style=flat-square" alt="no ai">
  <img src="https://img.shields.io/badge/no%20server-offline-7C3AED?style=flat-square" alt="no server">
  <img src="https://img.shields.io/badge/license-MIT-blue?style=flat-square" alt="MIT">
  <img src="https://img.shields.io/pypi/pyversions/repoarch?style=flat-square" alt="python">
  <img src="https://img.shields.io/pypi/v/repoarch?style=flat-square" alt="pypi version">
  <a href="https://github.com/users/dsk-dev-ai/packages/container/package/repoarch"><img src="https://img.shields.io/badge/docker-ghcr-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker GHCR"></a>
  <a href="https://github.com/dsk-dev-ai/repoarch/actions"><img src="https://img.shields.io/github/actions/workflow/status/dsk-dev-ai/repoarch/ci.yml?style=flat-square" alt="CI"></a>
  <a href="https://github.com/sponsors/dsk-dev-ai"><img src="https://img.shields.io/badge/sponsor-❤️-ea4aaa?style=flat-square" alt="sponsor"></a>
</p>

# repoarch 🗺️

**Turn any codebase into beautiful architecture diagrams — one command, no AI, no server, runs on any laptop.**

Drop in a folder, get a clean, shareable architecture map. **Zero dependencies. Pure Python stdlib.** Package-aware maps for real codebases, and a **100% offline HTML file with Mermaid embedded** — works on a Raspberry Pi, a 2015 laptop, or an air-gapped cloud VM.

<p align="center">
  <em>↓ one command: scan a codebase, generate the diagram, open the offline HTML ↓</em>
</p>

<p align="center">
  <img src="docs/demo.gif" alt="repoarch demo: repoarch gin turns a codebase into an offline architecture diagram" width="800">
</p>

<p align="center">
  <a href="https://dsk-dev-ai.github.io/repoarch/#examples">See real diagrams generated from FastAPI, Requests, and Gin →</a>
</p>

---

## ✨ Features

| | |
|---|---|
| 🗂️ **4 output formats** | interactive offline `HTML`, `Mermaid .mmd`, `Graphviz .dot`, structured `JSON` |
| 🌍 **14 languages** | Python · Go · JS/TS · Java · Rust · Ruby · PHP · C/C++ · C# · Kotlin · Swift · Dart |
| 🧭 **Package-aware maps** | understands `src/` layouts, Python packages, JS/TS modules, Go packages, and relative imports |
| 📊 **Graph metrics** | density, average degree, and core/backbone component ranking |
| ⚙️ **Config file** | `.repoarch` for repeatable, project-specific runs |
| 🔍 **Smart scanning** | gitignore-aware, `--exclude`, `--lang`, `--min-degree` filters |
| 🤖 **Agent-ready** | installs as a skill for Cursor, Claude Code, Codex, and OpenCode |
| 🔌 **100% offline** | Mermaid is bundled into the HTML — no CDN, no server, no API keys |

## ✨ Why repoarch

- **No AI.** No API keys. No paid services. Runs offline forever — your code never leaves your machine.
- **No server.** Output is a **single self-contained HTML file** with Mermaid embedded — it opens with no network connection and can be emailed, committed, or hosted anywhere.
- **Zero dependencies.** Pure Python standard library — installs in one command, works everywhere.
- **Package-aware.** Resolves Python relative imports and `src/` layouts, JS/TS relative modules, and Go module paths — not just top-level folders.
- **Any language.** Python, Go, JS/TS, Java, Rust, Ruby, PHP, C/C++, C#, Kotlin, Swift, Dart — detected automatically.
- **Instant.** Scans and renders a project in under a second.
- **Agent-friendly.** Works great as a tool for Cursor, Claude Code, Codex, and OpenCode.

## 🔧 Install

```bash
# one line, no dependencies
pip install repoarch
```

Or run without installing anything:

```bash
# clone this repo, then:
python -m repoarch /path/to/your/codebase
```

## 🐳 Docker

Pre-built images are published to the [GitHub Container Registry](https://github.com/users/dsk-dev-ai/packages/container/package/repoarch) (`ghcr.io/dsk-dev-ai/repoarch`) on every release. Pull, point it at any folder, and never install Python:

```bash
docker pull ghcr.io/dsk-dev-ai/repoarch:1.1.0   # or :latest

# map a folder to ./out and read the HTML
docker run --rm -v "$PWD:/app" \
  ghcr.io/dsk-dev-ai/repoarch:latest /app -o /app/out
# -> /app/out/architecture.html
```

## 🤖 Agent skill (Cursor · Claude Code · Codex · OpenCode)

Works as a first-class skill in your favorite AI coding agent — ask it to
"map this repo" and get a verified architecture diagram.

```bash
# one-command install for all agents (or: cli, cursor, claude, codex, opencode)
./install.sh all

# or use archify-style agent skill install
npx skills add dsk-dev-ai/repoarch
```

Then just tell your agent:

```text
Use repoarch to map this repository's architecture.
```

## 🚀 Quick start

```bash
# generate diagrams for any folder and open the offline HTML
repoarch /path/to/codebase -o out/ --open

# or open it yourself
open out/architecture.html          # macOS
xdg-open out/architecture.html      # Linux
start out/architecture.html         # Windows
```

Output:

| File | What it is |
|---|---|
| `architecture.html` | Interactive, self-contained diagram with Mermaid embedded (dark/light, zoom, live edit, **100% offline**) |
| `architecture.mmd` | Raw [Mermaid](https://mermaid.js.org) source |
| `architecture.dot` | [Graphviz](https://graphviz.org) `dot` source for external tools |
| `architecture.json` | Structured component / edge / metric metadata |

### Real-world examples

| Repository | Components | Relationships | Command |
|---|---:|---:|---|
| [FastAPI](https://github.com/tiangolo/fastapi) | 12 | 47 | `repoarch fastapi -x tests -x docs_src -x docs -x scripts --min-degree 8` |
| [Requests](https://github.com/psf/requests) | 8 | 33 | `repoarch requests -x tests -x docs --min-degree 8` |
| [Gin](https://github.com/gin-gonic/gin) | 8 | 14 | `repoarch gin --min-degree 2` |

[View the generated diagrams →](https://dsk-dev-ai.github.io/repoarch/#examples)

## 🛠️ Options

```bash
repoarch path [options]
```

| Flag | Description |
|---|---|
| `-o, --output` | Where to write the files (default: `.`) |
| `--name` | Custom diagram title (default: folder name) |
| `--min-degree N` | Hide low-importance components to declutter large projects |
| `-x, --exclude` | Path(s) to exclude (repeatable), e.g. `-x tests -x docs` |
| `--lang` | Only include these languages (repeatable), e.g. `--lang python --lang go` |
| `-d, --direction` | Flow direction: `LR` (default), `TB`, `RL`, `BT` |
| `--format` | Outputs to write: `all` (default), `html`, `mmd`, `json`, `dot` |
| `--open` | Open the generated HTML in your browser (requires `--format all` or `html`) |
| `-c, --config` | Path to a `.repoarch` config file (auto-detected by default) |
| `--no-gitignore` | Do not honor `.gitignore` during the scan |
| `--json` | Write `architecture.json` metadata (implied by `--format json/all`) |
| `--version` | Print version and exit |

### Example

```bash
# plot only Python + Go, left-to-right, include metrics
repoarch ./myapp -o out --lang python --lang go -d LR --format all

# use a config file, declutter
repoarch ./bigrepo -c .repoarch --min-degree 2
```

## 🧠 How it works

1. **Scan** — walks the folder, skips `.git`, `node_modules`, `venv`, and other noise.
2. **Classify** — detects the language of every source file by extension.
3. **Extract** — parses imports per language (Python AST, plus regex, stdlib only).
4. **Group** — maps files to packages/modules; resolves relative imports and Go module paths.
5. **Score** — ranks components by how central they are to the system.
6. **Render** — emits Mermaid + a self-contained, 100% offline HTML viewer with Mermaid embedded.

## 🗺️ Language support

Python · Go · JavaScript · TypeScript · Java · Rust · Ruby · PHP · C · C++ · C# · Kotlin · Swift · Dart

## 📊 Metrics

With `--format all` or `--json`, repoarch reports graph metrics in `architecture.json`:

- **Density** — how connected the module graph is
- **Average degree** — mean in/out edges per component
- **Core components** — the modules with the most relationships (your real architecture backbone)
- **Top components** — ranked by importance

## 🤝 Contributing

Issues, pull requests, and real-world diagrams are welcome. Want to add a language? It's one entry in `repoarch/parser.py`.

## ❤️ Sponsors

repoarch is free, open source, and has **zero dependencies and zero running costs** to stay that way. If it saves you time, consider [sponsoring the project](https://github.com/sponsors/dsk-dev-ai) — every bit helps keep it free forever.

<table>
  <tr>
    <td align="center">
      <a href="https://github.com/sponsors/dsk-dev-ai"><img src="https://img.shields.io/badge/❤️%20Become%20a%20sponsor-ea4aaa?style=for-the-badge" alt="Sponsor repoarch"></a><br/>
      <sub>Support free, local-first dev tools</sub>
    </td>
  </tr>
</table>

> Want to sponsor repoarch or list your product here? [Open an issue](https://github.com/dsk-dev-ai/repoarch/issues).

## ⭐ Support

If repoarch saved you an hour of diagram-drawing, **give it a star** ⭐ — it helps more developers find it.

## 📄 License

[MIT](LICENSE) — free to use, modify, and distribute.
