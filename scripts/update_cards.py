#!/usr/bin/env python3
"""Regenerate profile project cards + stack chips from the GitHub API.
Stdlib only. Run by .github/workflows/update-cards.yml (weekly + manual).
Featured projects and categories are curated here; everything else is live data.
"""
import html, json, os, pathlib, urllib.request

USER = "weapon111"
FEATURED = [
    ("dsh-delete-conversation", "插件工具", "#ff5a26", -1.2, False),
    ("beui-demo", "移动端", "#5f8a6b", -0.6, True),   # middle card: cream paper, the one lively accent
    ("music-lyric-visualizer", "影音可视化", "#c96f4a", -0.8, False),
]
ROOT = pathlib.Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

def api(path):
    req = urllib.request.Request(f"https://api.github.com{path}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "weapon111-profile-cards"})
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

def esc(s): return html.escape(str(s or ""), quote=True)

def card(name, cat, color, rot, delay, repo, paper=False):
    fill = "#f4efe6" if paper else "#1e1913"
    title_c = "#14110d" if paper else "#f4efe6"
    desc_c = "#4a4234" if paper else "#cfc4ae"
    meta_c = "#6d6046" if paper else "#a89a83"
    desc = (repo.get("description") or "").strip()
    if len(desc) > 54: desc = desc[:53].rstrip() + "…"
    lang = repo.get("language") or "—"
    stars = repo.get("stargazers_count", 0)
    updated = (repo.get("pushed_at") or "")[:10]
    meta = f"{lang}  ·  ★ {stars}  ·  更新 {updated}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="580" height="190" viewBox="0 0 580 190" role="img" aria-label="{esc(name)}">
  <defs><pattern id="g" width="28" height="28" patternUnits="userSpaceOnUse"><path d="M28 0H0V28" fill="none" stroke="#f4efe6" stroke-opacity="0.05"/></pattern></defs>
  <rect width="580" height="190" fill="#14110d"/>
  <rect width="580" height="190" fill="url(#g)"/>
  <g>
    <animate attributeName="opacity" values="0;1" begin="{delay}s" dur="0.7s" fill="freeze"/>
    <animateTransform attributeName="transform" type="translate" values="0 26;0 0" begin="{delay}s" dur="0.7s" fill="freeze"/>
    <g transform="rotate({rot} 290 95)">
      <rect x="22" y="20" width="536" height="150" fill="{fill}" stroke="#f4efe6" stroke-opacity="0.25" stroke-width="1.5"/>
      <rect x="22" y="20" width="536" height="150" fill="none" stroke="{color}" stroke-width="3" stroke-dasharray="536 150" stroke-dashoffset="0">
        <animate attributeName="stroke-dashoffset" values="686;0" begin="{delay+0.2}s" dur="1.1s" fill="freeze"/>
      </rect>
      <rect x="252" y="8" width="76" height="20" fill="#e8dcc0" opacity="0.85" transform="rotate(-3 290 18)"/>
      <g transform="rotate(-2 90 48)"><rect x="42" y="34" width="96" height="28" fill="{color}"/><text x="90" y="53" text-anchor="middle" font-family="ui-monospace,Menlo,monospace" font-size="15" font-weight="700" fill="#14110d">{esc(cat)}</text></g>
      <text x="42" y="102" font-family="ui-monospace,Menlo,monospace" font-size="25" font-weight="700" fill="{title_c}">{esc(name)}</text>
      <text x="42" y="132" font-family="Inter,system-ui,sans-serif" font-size="17" fill="{desc_c}">{esc(desc)}</text>
      <text x="42" y="158" font-family="ui-monospace,Menlo,monospace" font-size="15" fill="{meta_c}">{esc(meta)}</text>
    </g>
  </g>
</svg>
'''

def stack(langs):
    colors = ["#ff5a26", "#e8b33d", "#5f8a6b", "#ff8a5c", "#c96f4a", "#a89a83"]
    chips, x = "", 42
    for i, name in enumerate(langs[:6]):
        w = 28 + len(name) * 11
        chips += f'''<g><animate attributeName="opacity" values="0;1" begin="{0.2+i*0.18}s" dur="0.5s" fill="freeze"/>
    <rect x="{x}" y="56" width="{w}" height="36" fill="#1e1913" stroke="{colors[i % len(colors)]}" stroke-width="1.5"/>
    <text x="{x+w/2}" y="79" text-anchor="middle" font-family="ui-monospace,Menlo,monospace" font-size="16" fill="#f4efe6">{esc(name)}</text></g>'''
        x += w + 14
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="900" height="120" viewBox="0 0 900 120" role="img" aria-label="技术栈">
<rect width="900" height="120" fill="#14110d"/>
<text x="42" y="38" font-family="ui-monospace,Menlo,monospace" font-size="18" fill="#ff8a5c">$ stack --tools</text>
{chips}
</svg>
'''

def main():
    ASSETS.mkdir(exist_ok=True)
    for i, (name, cat, color, rot, paper) in enumerate(FEATURED):
        repo = api(f"/repos/{USER}/{name}")
        (ASSETS / f"card-{name}.svg").write_text(card(name, cat, color, rot, i * 0.35, repo, paper))
        print("card", name)
    repos = api(f"/users/{USER}/repos?per_page=100&type=owner")
    counts = {}
    for r in repos:
        if r.get("fork") or not r.get("language"): continue
        counts[r["language"]] = counts.get(r["language"], 0) + 1
    langs = [k for k, _ in sorted(counts.items(), key=lambda kv: -kv[1])]
    (ASSETS / "stack.svg").write_text(stack(langs))
    print("stack", langs[:6])

if __name__ == "__main__":
    main()
