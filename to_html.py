import os, sys, html

# Scan a directory for .html files and build a nested, collapsible index.html.
ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
OUT  = os.path.join(ROOT, "index.html")

def new_node():
    return {"files": [], "dirs": {}}

tree = new_node()

for dirpath, dirnames, filenames in os.walk(ROOT):
    dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))  # skip hidden
    rel_dir = os.path.relpath(dirpath, ROOT).replace(os.sep, "/")

    files = []
    for fn in filenames:
        if not fn.lower().endswith((".html", ".htm")):
            continue
        rel = fn if rel_dir == "." else f"{rel_dir}/{fn}"
        if rel == "index.html":  # never list ourselves
            continue
        files.append((fn, rel))

    if not files:  # prune empty folders
        continue

    node = tree
    if rel_dir != ".":
        for part in rel_dir.split("/"):
            node = node["dirs"].setdefault(part, new_node())
    node["files"] = files

def count(node):
    return len(node["files"]) + sum(count(c) for c in node["dirs"].values())

def render(node):
    out = []
    for dname in sorted(node["dirs"], key=str.lower):
        child = node["dirs"][dname]
        out.append("<details>")
        out.append(
            f"<summary>{html.escape(dname)}"
            f"<span class='n'> ({count(child)})</span></summary>"
        )
        out.append("<div class='kids'>")
        out.extend(render(child))
        out.append("</div></details>")

    if node["files"]:
        out.append("<ul class='files'>")
        for fn, rel in sorted(node["files"], key=lambda t: t[0].lower()):
            label = os.path.splitext(fn)[0]
            out.append(
                f"<li class='file' data-path='{html.escape(rel.lower())}'>"
                f"<a href='{html.escape(rel)}' title='{html.escape(rel)}'>"
                f"{html.escape(label)}</a></li>"
            )
        out.append("</ul>")
    return out


body  = "\n".join(render(tree))
total = count(tree)

page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Index</title>
<style>
  :root{{--fg:#222;--dim:#999;--line:#e8e8e8;--acc:#0b5fff;}}
  @media (prefers-color-scheme: dark){{
    :root{{--fg:#e6e6e6;--dim:#8a8a8a;--line:#333;--acc:#5b9bff;}}
    body{{background:#161616}}
  }}
  *{{box-sizing:border-box}}
  html{{-webkit-text-size-adjust:100%}}
  body{{margin:0;padding:16px 16px 40px;color:var(--fg);
       font:15px/1.65 system-ui,-apple-system,"Segoe UI",sans-serif}}
  .wrap{{max-width:920px;margin:0 auto}}
  h1{{font-size:18px;margin:0 0 12px}}
  #q{{width:100%;padding:10px 12px;margin:0 0 16px;font-size:16px;  /* 16px avoids iOS zoom */
     border:1px solid var(--line);border-radius:8px;background:transparent;color:inherit}}
  #q:focus{{outline:none;border-color:var(--acc)}}
  details{{margin:2px 0}}
  summary{{cursor:pointer;font-weight:600;padding:6px 0;font-size:15px}}
  .n{{color:var(--dim);font-weight:400;margin-left:4px}}
  .kids{{margin-left:2px;padding-left:10px;border-left:1px solid var(--line)}}
  ul.files{{margin:2px 0 4px;padding:0;list-style:none;
           columns:2;column-gap:24px}}
  li.file{{padding:2px 0;break-inside:avoid;-webkit-column-break-inside:avoid}}
  a{{color:var(--acc);text-decoration:none;overflow-wrap:anywhere}}
  a:hover{{text-decoration:underline}}
  .empty,.hint{{color:var(--dim);font-size:13px}}
  .hint{{margin:0 0 12px}}
  hr.sep{{border:0;border-top:1px solid var(--line);margin:28px 0}}
  .profile{{margin:0 0 8px}}
  .name{{font-weight:600;font-size:15px}}
  .bio-list{{margin:4px 0 0;padding-left:20px}}
  .bio-list li{{margin:2px 0}}
  @media (max-width:600px){{                    /* phone: single column, bigger taps */
    body{{padding:12px 12px 32px;font-size:15px}}
    ul.files{{columns:1}}
    li.file{{padding:4px 0}}
    summary{{padding:8px 0}}
  }}
  @media (min-width:601px) and (max-width:1000px){{ ul.files{{columns:2}} }}
  @media (min-width:1001px){{ ul.files{{columns:3}} }}
</style>
</head>
<body><div class="wrap">
<h1>Contents</h1>
<input id="q" placeholder="Filter…" autocomplete="off">
<noscript><p class="hint">JavaScript is off, all folders below are open.</p></noscript>
{body or "<p class='empty'>No HTML files found.</p>"}

<hr class="sep">
<footer class="profile">
  <div class="name">NiOOH’s website</div>
  <ul class="bio-list">
    <li>Hi, I’m <a href="https://github.com/niooh">@niooh</a>.</li>
    <li>Here I have provided some potentially useful resources or tools, and I would be very honored if they could help some people.</li>
  </ul>
</footer>
</div>
<script>
const q = document.getElementById('q');
const files = [...document.querySelectorAll('li.file')];
const dirs  = [...document.querySelectorAll('details')];

q.addEventListener('input', () => {{
  const k = q.value.trim().toLowerCase();
  files.forEach(li => {{
    li.style.display = (!k || li.dataset.path.includes(k)) ? '' : 'none';
  }});
  // children come after their parent in DOM order, so walk backwards
  for (let i = dirs.length - 1; i >= 0; i--) {{
    const d = dirs[i];
    let visible = 0;
    d.querySelectorAll(':scope > .kids > ul.files > li.file').forEach(li => {{
      if (li.style.display !== 'none') visible++;
    }});
    d.querySelectorAll(':scope > .kids > details').forEach(c => {{
      if (c.style.display !== 'none') visible++;
    }});
    d.style.display = visible ? '' : 'none';
    d.open = !!k && visible > 0;
  }}
}});
</script>
</body></html>"""

with open(OUT, "w", encoding="utf-8") as f:
    f.write(page)

print(f"Generated {OUT}, {total} page{'s' if total != 1 else ''}")
