#!/usr/bin/env python3
"""Repo Inventory: shows your public repos as items in a game-style inventory.
Each repo pops into a slot with a gem in its language colour and a rarity
border (legendary / epic / rare / common, ranked by stars, forks and size).

Usage:
  GITHUB_TOKEN=... python inventory.py <username> [out.svg]
  (works without a token too, just with GitHub's lower rate limit)
"""
import hashlib, json, math, os, sys, urllib.request
from xml.sax.saxutils import escape

COLS, MIN_SLOTS = 6, 12
SLOT_W, SLOT_H, GAP, PAD, TOP = 104, 122, 10, 22, 70
POP_START, POP_STEP = 6.0, 0.18   # seconds: wait for the intro, then one item at a time

RARITY = [("LEGENDARY", "#f0b429"), ("EPIC", "#a371f7"), ("RARE", "#58a6ff"), ("COMMON", "#8b949e")]
LANG = {"Python": "#3572A5", "JavaScript": "#f1e05a", "TypeScript": "#3178c6", "HTML": "#e34c26",
        "CSS": "#663399", "Java": "#b07219", "C++": "#f34b7d", "C": "#555555", "Go": "#00ADD8",
        "Rust": "#dea584", "Jupyter Notebook": "#DA5B0B", "Shell": "#89e051", "Kotlin": "#A97BFF",
        "Swift": "#F05138", "Dart": "#00B4AB", "PHP": "#4F5D95", "Ruby": "#701516", "C#": "#178600"}
ABBR = {"Python": "Py", "JavaScript": "JS", "TypeScript": "TS", "Jupyter Notebook": "Nb",
        "C++": "C++", "C#": "C#", "Shell": "Sh"}


def fetch(username):
    req = urllib.request.Request(
        f"https://api.github.com/users/{username}/repos?per_page=100&sort=pushed",
        headers={"User-Agent": "repo-inventory", "Accept": "application/vnd.github+json",
                 **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"} if os.environ.get("GITHUB_TOKEN") else {})})
    with urllib.request.urlopen(req) as r:
        repos = json.load(r)
    repos = [r for r in repos if not r["fork"] and r["name"].lower() != username.lower()]
    repos.sort(key=lambda r: -(r["stargazers_count"] * 50 + r["forks_count"] * 20 + math.log1p(r["size"])))
    return repos


def lang_color(lang):
    if not lang:
        return "#6e7681"
    return LANG.get(lang) or "#" + hashlib.md5(lang.encode()).hexdigest()[:6]


def hexagon(cx, cy, r):
    return " ".join(f"{cx + r * math.cos(math.radians(60 * i - 90)):.1f},{cy + r * math.sin(math.radians(60 * i - 90)):.1f}"
                    for i in range(6))


def render(username, repos):
    items = repos[:max(MIN_SLOTS, len(repos))]
    slots = max(MIN_SLOTS, math.ceil(len(items) / COLS) * COLS)
    rows = slots // COLS
    width = PAD * 2 + COLS * SLOT_W + (COLS - 1) * GAP
    height = TOP + rows * SLOT_H + (rows - 1) * GAP + PAD
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" width="{width}" height="{height}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">
<style>
  .item {{ transform-box: fill-box; transform-origin: center; opacity: 0;
          animation: pop .55s cubic-bezier(.2,1.6,.4,1) forwards; }}
  @keyframes pop {{ 0% {{ opacity: 0; transform: scale(.2) translateY(30px); }}
                   60% {{ opacity: 1; }} 100% {{ opacity: 1; transform: scale(1); }} }}
  .flash {{ opacity: 0; animation: flash .7s ease-out forwards; }}
  @keyframes flash {{ 0% {{ opacity: .9; }} 100% {{ opacity: 0; }} }}
  .shine {{ animation: shine 3.2s ease-in-out infinite; }}
  @keyframes shine {{ 0%, 55% {{ transform: translateX(-140px); }} 100% {{ transform: translateX(160px); }} }}
  .gem {{ transform-box: fill-box; transform-origin: center; animation: bob 2.4s ease-in-out infinite; }}
  @keyframes bob {{ 0%, 100% {{ transform: translateY(0); }} 50% {{ transform: translateY(-3px); }} }}
  .count {{ opacity: 0; animation: fadein .6s ease forwards; }}
  @keyframes fadein {{ to {{ opacity: 1; }} }}
</style>
<defs>
  <linearGradient id="shine" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <radialGradient id="slotbg" cx=".5" cy=".35" r=".8"><stop offset="0" stop-color="#1c2230"/><stop offset="1" stop-color="#11151c"/></radialGradient>
</defs>
<rect x="1" y="1" width="{width - 2}" height="{height - 2}" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="2"/>
<text x="{PAD}" y="42" fill="#e6edf3" font-size="20" font-weight="700" letter-spacing="3">INVENTORY</text>
<text x="{PAD + 150}" y="42" fill="#8b949e" font-size="13">{escape(username)}'s repositories</text>
<text class="count" style="animation-delay:{POP_START + len(items) * POP_STEP:.2f}s" x="{width - PAD}" y="42" fill="#8b949e" font-size="13" text-anchor="end">{len(items)} / {slots}</text>
<line x1="{PAD}" y1="54" x2="{width - PAD}" y2="54" stroke="#21262d"/>
''']
    for i in range(slots):
        col, row = i % COLS, i // COLS
        x, y = PAD + col * (SLOT_W + GAP), TOP + row * (SLOT_H + GAP)
        out.append(f'<rect x="{x}" y="{y}" width="{SLOT_W}" height="{SLOT_H}" rx="10" fill="#0b0f15" stroke="#21262d" stroke-dasharray="4 4"/>')
        if i >= len(items):
            continue
        r = items[i]
        rarity, rc = RARITY[min(i, 3)]
        lang = r["language"]
        lc = lang_color(lang)
        name = r["name"] if len(r["name"]) <= 12 else r["name"][:11] + "…"
        abbr = ABBR.get(lang, (lang or "?")[:2])
        stars = r["stargazers_count"]
        tip = escape(f'{r["name"]}{" — " + r["description"] if r["description"] else ""}')
        delay = POP_START + i * POP_STEP
        cx, cy = x + SLOT_W / 2, y + 44
        shine = ""
        if i == 0:
            shine = (f'<clipPath id="c{i}"><rect x="{x}" y="{y}" width="{SLOT_W}" height="{SLOT_H}" rx="10"/></clipPath>'
                     f'<g clip-path="url(#c{i})"><rect class="shine" x="{x - 20}" y="{y}" width="60" height="{SLOT_H}" fill="url(#shine)"/></g>')
        out.append(f'''<g class="item" style="animation-delay:{delay:.2f}s"><title>{tip}</title>
  <rect x="{x}" y="{y}" width="{SLOT_W}" height="{SLOT_H}" rx="10" fill="url(#slotbg)" stroke="{rc}" stroke-width="2"/>
  <rect x="{x + 3}" y="{y + 3}" width="{SLOT_W - 6}" height="{SLOT_H - 6}" rx="8" fill="none" stroke="{rc}" stroke-opacity=".25" stroke-width="4"/>
  <g class="gem" style="animation-delay:{i * 0.3:.1f}s">
    <circle cx="{cx}" cy="{cy}" r="26" fill="{lc}" opacity=".18"/>
    <polygon points="{hexagon(cx, cy, 22)}" fill="{lc}" stroke="#ffffff" stroke-opacity=".35" stroke-width="1.5"/>
    <polygon points="{hexagon(cx, cy - 4, 11)}" fill="#ffffff" opacity=".18"/>
    <text x="{cx}" y="{cy + 5}" fill="#ffffff" font-size="14" font-weight="700" text-anchor="middle">{escape(abbr)}</text>
  </g>
  <text x="{cx}" y="{y + 88}" fill="#e6edf3" font-size="11.5" font-weight="700" text-anchor="middle">{escape(name)}</text>
  <text x="{cx}" y="{y + 103}" fill="{rc}" font-size="8.5" letter-spacing="1.5" text-anchor="middle">{rarity}</text>
  {'<text x="%d" y="%d" fill="#e3b341" font-size="10" text-anchor="end">★%d</text>' % (x + SLOT_W - 8, y + 16, stars) if stars else ''}
  <text x="{x + 8}" y="{y + 16}" fill="#8b949e" font-size="9">{escape((lang or "")[:10])}</text>
  {shine}
  <rect class="flash" style="animation-delay:{delay:.2f}s" x="{x}" y="{y}" width="{SLOT_W}" height="{SLOT_H}" rx="10" fill="{rc}"/>
</g>''')
    out.append("</svg>")
    return "\n".join(out)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    username = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else "dist/inventory.svg"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    repos = fetch(username)
    with open(out, "w") as f:
        f.write(render(username, repos))
    print(f"Wrote {out} with {len(repos)} items")


if __name__ == "__main__":
    main()
