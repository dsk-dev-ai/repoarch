"""Render Mermaid and a rich self-contained HTML output."""

import functools
import html
import json
import os

MERMAID_PATH = os.path.join(os.path.dirname(__file__), "vendor", "mermaid.min.js")


@functools.lru_cache(maxsize=1)
def _mermaid_bundle():
    with open(MERMAID_PATH, "r", encoding="utf-8") as f:
        return f.read().replace("</script", "<\\/script")


def _label(text):
    return (
        str(text)
        .replace("&", "&amp;")
        .replace('"', "&quot;")
        .replace("\r", " ")
        .replace("\n", " ")
    )


def to_mermaid_graph(components, edges, direction="LR"):
    id_by = {c: f"n{i}" for i, c in enumerate(components)}
    lines = [f"flowchart {direction.upper()}"]
    for c in components:
        lines.append(f'    {id_by[c]}["{_label(c)}"]')
    for (a, b), w in edges.items():
        if a not in id_by or b not in id_by:
            continue
        label = f"|{w}|" if w > 1 else ""
        lines.append(f"    {id_by[a]} -->{label} {id_by[b]}")
    return "\n".join(lines)


def to_dot_graph(components, edges, direction="LR"):
    """Graphviz DOT format (for use with dot/neato or graphviz-based viewers)."""
    rankdir = {"LR": "LR", "TB": "TB", "RL": "RL", "BT": "BT"}.get(direction, "LR")
    lines = ["digraph architecture {"]
    lines.append(f"  rankdir={rankdir};")
    lines.append('  graph [fontname="System UI", splines=true];')
    lines.append(
        '  node [shape=box, style="rounded,filled", fillcolor="#1f2430", '
        'color="#7C3AED", fontcolor="#e6edf3", fontname="System UI"];'
    )
    lines.append('  edge [color="#94a3b8", fontname="System UI"];')
    for c in components:
        safe = '"' + c.replace('"', '\\"') + '"'
        lines.append(f"  {safe};")
    for (a, b), w in edges.items():
        sa = '"' + a.replace('"', '\\"') + '"'
        sb = '"' + b.replace('"', '\\"') + '"'
        label = f' [label="{w}", penwidth={min(w, 5)}]' if w > 1 else ""
        lines.append(f"  {sa} -> {sb}{label};")
    lines.append("}")
    return "\n".join(lines)


def to_html(components, edges, mermaid_code, title="architecture", direction="LR"):
    mermaid_json = json.dumps(mermaid_code)
    nodes_json = json.dumps(components)
    edges_json = json.dumps([[a, b, w] for (a, b), w in edges.items()])
    title_html = html.escape(title)
    mermaid_js = _mermaid_bundle()
    nc = len(components)
    ne = len(edges)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>repoarch — {title_html}</title>
<script>
{mermaid_js}
</script>
<style>
  :root {{ color-scheme: light dark; }}
  * {{ box-sizing: border-box; }}
  body {{ font-family: system-ui, sans-serif; margin: 0; background: #fff; color: #111; }}
  @media (prefers-color-scheme: dark) {{ body {{ background: #0d1117; color: #e6edf3; }} }}
  header {{ padding: 16px 24px; display: flex; align-items: center; gap: 12px;
           border-bottom: 1px solid #e5e7eb; flex-wrap: wrap; }}
  @media (prefers-color-scheme: dark) {{ header {{ border-color: #30363d; }} }}
  h1 {{ font-size: 18px; margin: 0; }}
  header .meta {{ opacity: .7; font-size: 13px; }}
  #controls {{ margin-left: auto; display: flex; gap: 8px; flex-wrap: wrap; }}
  button {{ cursor: pointer; border: 1px solid #ccc; background: #f6f8fa; border-radius: 6px;
            padding: 6px 12px; font-size: 13px; font-family: inherit; }}
  @media (prefers-color-scheme: dark) {{ button {{ background: #21262d; border-color: #30363d; color: #e6edf3; }} }}
  button:hover {{ filter: brightness(.95); }}
  main {{ display: flex; height: calc(100vh - 122px); }}
  #canvas-wrap {{ flex: 1; overflow: auto; padding: 24px; display: flex; justify-content: center; }}
  #diagram {{ width: 100%; max-width: 880px; display: flex; justify-content: center; }}
  #diagram > .mermaid {{ width: 100%; margin: 0; padding: 0; border: 0; background: transparent; display: flex; justify-content: center; }}
  #diagram svg {{ width: 100% !important; max-width: 100% !important; height: auto !important; }}
  #editor {{ width: 0; overflow: hidden; transition: width .2s; border-left: 1px solid #e5e7eb; }}
  @media (prefers-color-scheme: dark) {{ #editor {{ border-color: #30363d; }} }}
  #editor.open {{ width: 42%; }}
  #editor textarea {{ width: 100%; height: 100%; border: 0; padding: 14px; resize: none;
                      font-family: ui-monospace, monospace; font-size: 13px; background: #f6f8fa; }}
  @media (prefers-color-scheme: dark) {{ #editor textarea {{ background: #161b22; color: #e6edf3; }} }}
  #statsbar {{ padding: 8px 24px; font-size: 12px; opacity: .7;
               border-top: 1px solid #e5e7eb; display: flex; gap: 18px; }}
  @media (prefers-color-scheme: dark) {{ #statsbar {{ border-color: #30363d; }} }}
  footer {{ padding: 12px 24px; font-size: 12px; opacity: .6;
            border-top: 1px solid #e5e7eb; text-align: center; }}
  @media (prefers-color-scheme: dark) {{ footer {{ border-color: #30363d; }} }}
</style>
</head>
<body>
<header>
  <h1>repoarch — {title_html}</h1>
  <span class="meta">{nc} components · {ne} relationships</span>
  <div id="controls">
    <button onclick="toggleTheme()">🌓 Theme</button>
    <button onclick="toggleEditor()">✏️ Edit</button>
    <button onclick="toggleFullscreen()">⛶ Fullscreen</button>
    <button onclick="download('architecture.mmd', currentSource)">⬇️ .mmd</button>
  </div>
</header>
<main>
  <div id="canvas-wrap"><div id="diagram"></div></div>
  <div id="editor"><textarea id="source" spellcheck="false"></textarea></div>
</main>
<div id="statsbar"><span>100% offline · no AI · no server · zero dependencies</span><span id="live-status"></span></div>
<footer>Generated by <strong>repoarch</strong></footer>
<script>
const mermaidCode = {mermaid_json};
const nodes = {nodes_json};
const edges = {edges_json};
let currentSource = mermaidCode;
let currentTheme = (window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'default');

document.getElementById('source').value = mermaidCode;

function doRender() {{
  document.getElementById('diagram').innerHTML = '<pre class="mermaid">' + currentSource + '</pre>';
  mermaid.initialize({{ startOnLoad: false, theme: currentTheme, securityLevel: 'strict' }});
  try {{
    mermaid.run({{ nodes: [document.querySelector('#diagram .mermaid')] }});
    document.getElementById('live-status').textContent = '✓ renders successfully';
  }} catch (e) {{
    document.getElementById('live-status').textContent = '⚠ syntax error — fix and re-run';
  }}
}}
function render() {{ mermaid.initialize({{ startOnLoad: false, theme: currentTheme }});
  document.getElementById('diagram').innerHTML = '<pre class="mermaid">' + currentSource + '</pre>';
  try {{ mermaid.run(); document.getElementById('live-status').textContent = '✓ renders successfully'; }}
  catch(e){{ document.getElementById('live-status').textContent = '⚠ syntax error'; }}
}}

function toggleTheme() {{
  currentTheme = (currentTheme === 'dark') ? 'default' : 'dark';
  const d = document.documentElement;
  d.style.colorScheme = (currentTheme === 'dark') ? 'dark' : 'light';
  render();
}}

function toggleEditor() {{
  document.getElementById('editor').classList.toggle('open');
  document.getElementById('source').value = currentSource;
}}

function toggleFullscreen() {{
  if (!document.fullscreenElement) document.documentElement.requestFullscreen();
  else document.exitFullscreen();
}}

document.getElementById('source').addEventListener('input', (e) => {{
  currentSource = e.target.value;
  render();
}});

function download(name, content) {{
  const blob = new Blob([content], {{ type: 'text/plain' }});
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
  URL.revokeObjectURL(a.href);
}}

render();
</script>
</body>
</html>
"""


def write_outputs(
    components,
    edges,
    out_dir,
    title="architecture",
    direction="LR",
    emit_html=True,
    emit_mmd=True,
):
    os.makedirs(out_dir, exist_ok=True)
    mmd = to_mermaid_graph(components, edges, direction)
    mmd_path = os.path.join(out_dir, "architecture.mmd")
    html_path = os.path.join(out_dir, "architecture.html")
    if emit_mmd:
        with open(mmd_path, "w") as f:
            f.write(mmd)
    if emit_html:
        with open(html_path, "w") as f:
            f.write(to_html(components, edges, mmd, title, direction))
    return (mmd_path if emit_mmd else None), (html_path if emit_html else None)
