#!/usr/bin/env python3
"""Regenerate profile project cards + stack chips from the GitHub API.
Stdlib only. Run by .github/workflows/update-cards.yml (weekly + manual).
Featured projects and categories are curated here; everything else is live data.
"""
import html, json, os, pathlib, urllib.request

USER = "weapon111"
# White journal palette: snow-white dot paper, mint / sakura pink / butter.
FEATURED = [
    ("dsh-delete-conversation", "插件工具", "#f7a8b8", -1.2, False),
    ("beui-demo", "移动端", "#7fc8a9", -0.6, True),
    ("music-lyric-visualizer", "影音可视化", "#f6d186", -0.8, False),
]
TINTS = {"#f7a8b8": "#fff0f3", "#7fc8a9": "#eef8f2", "#f6d186": "#fff7e8"}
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
    # Full-width canvas (1000) matching every other profile SVG: white
    # dot paper blending into GitHub's light background, pastel sticky-note
    # card with a slight tilt + tape. Text stays dark ink for contrast.
    fill = TINTS.get(color, "#fff7e8")
    title_c = "#2b2b26"
    desc_c = "#4a4d45"
    meta_c = "#6b6f66"
    desc = (repo.get("description") or "").strip()
    if len(desc) > 62: desc = desc[:61].rstrip() + "…"
    lang = repo.get("language") or "—"
    stars = repo.get("stargazers_count", 0)
    updated = (repo.get("pushed_at") or "")[:10]
    meta = f"{lang}  ·  ★ {stars}  ·  更新 {updated}"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="264" viewBox="0 0 1000 264" role="img" aria-label="{esc(name)}">
  <defs><pattern id="g" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="2" fill="#cfe3d8"/></pattern></defs>
  <rect width="1000" height="264" fill="#ffffff"/>
  <rect width="1000" height="264" fill="url(#g)"/>
  <g>
    <animateTransform attributeName="transform" type="translate" values="0 10;0 0" begin="{delay}s" dur="0.7s" fill="freeze"/>
    <g transform="rotate({rot} 500 132)">
      <rect x="30" y="36" width="940" height="192" rx="16" fill="{fill}" stroke="{color}" stroke-width="2"/>
      <rect x="30" y="36" width="940" height="192" fill="none" stroke="{color}" stroke-width="3" stroke-dasharray="940 192" stroke-dashoffset="0">
        <animate attributeName="stroke-dashoffset" values="1132;0" begin="{delay+0.2}s" dur="1.1s" fill="freeze"/>
      </rect>
      <rect x="452" y="20" width="96" height="24" rx="3" fill="{color}" opacity="0.75" transform="rotate(-3 500 32)"/>
      <g transform="rotate(-2 139 72)"><rect x="64" y="52" width="150" height="40" rx="20" fill="{color}"/><text x="139" y="79" text-anchor="middle" font-family="ui-monospace,Menlo,monospace" font-size="20" font-weight="700" fill="#2b2b26">{esc(cat)}</text></g>
      <text x="64" y="148" font-family="ui-monospace,Menlo,monospace" font-size="38" font-weight="700" fill="{title_c}">{esc(name)}</text>
      <text x="64" y="188" font-family="Inter,system-ui,sans-serif" font-size="25" fill="{desc_c}">{esc(desc)}</text>
      <text x="64" y="220" font-family="ui-monospace,Menlo,monospace" font-size="21" fill="{meta_c}">{esc(meta)}</text>
    </g>
  </g>
</svg>
'''

def stack(langs):
    colors = ["#f7a8b8", "#7fc8a9", "#f6d186", "#f7a8b8", "#7fc8a9", "#f6d186"]
    tints = ["#fff0f3", "#eef8f2", "#fff7e8", "#fff0f3", "#eef8f2", "#fff7e8"]
    langs = langs[:6]
    # Stretch chips to fill the full 1000-wide canvas (48px margins, 16px gaps)
    natural = [48 + len(name) * 14 for name in langs]
    avail = 1000 - 96 - 16 * max(len(langs) - 1, 0)
    extra = max(avail - sum(natural), 0) / max(len(langs), 1)
    chips, x = "", 48
    for i, name in enumerate(langs):
        w = natural[i] + extra
        chips += f'''<g>
    <rect x="{x:.0f}" y="76" width="{w:.0f}" height="52" rx="26" fill="{tints[i % len(tints)]}" stroke="{colors[i % len(colors)]}" stroke-width="2"/>
    <text x="{x+w/2:.0f}" y="110" text-anchor="middle" font-family="ui-monospace,Menlo,monospace" font-size="22" font-weight="700" fill="#2b2b26">{esc(name)}</text></g>'''
        x += w + 16
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="168" viewBox="0 0 1000 168" role="img" aria-label="技术栈">
  <defs><pattern id="g" width="28" height="28" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r="2" fill="#cfe3d8"/></pattern></defs>
  <rect width="1000" height="168" fill="#ffffff"/>
  <rect width="1000" height="168" fill="url(#g)"/>
  <text x="48" y="52" font-family="ui-monospace,Menlo,monospace" font-size="24" fill="#2e7d5b">$ stack --tools</text>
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
