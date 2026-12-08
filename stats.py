#!/usr/bin/env python3
"""Player stats card: level + XP from real contributions, streaks, best day,
and achievement badges that unlock as you hit milestones. Rebuilt every hour
by the workflow from docs/data.json (written by data.py) and your public repos.

Usage:
  python stats.py <username> [docs/data.json] [dist/stats.svg]
  (set REPOS_JSON=path to read repos from a file instead of the API)
"""
import datetime, json, math, os, sys, urllib.request
from xml.sax.saxutils import escape

W, H = 860, 330


def load(username, data_path):
    with open(data_path) as f:
        data = json.load(f)
    if os.environ.get("REPOS_JSON"):
        with open(os.environ["REPOS_JSON"]) as f:
            repos = json.load(f)
    else:
        req = urllib.request.Request(f"https://api.github.com/users/{username}/repos?per_page=100",
                                     headers={"User-Agent": "player-stats", **({"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"}
                                                                              if os.environ.get("GITHUB_TOKEN") else {})})
        with urllib.request.urlopen(req) as r:
            repos = json.load(r)
    repos = [r for r in repos if not r["fork"]]
    return data, repos


def compute(data, repos):
    days = [(d, c) for wk in data["weeks"] for d, c, _ in wk]
    counts = [c for _, c in days]
    longest = cur = 0
    for c in counts:
        cur = cur + 1 if c else 0
        longest = max(longest, cur)
    current = 0                                     # today may still be empty, so start from yesterday then
    i = len(counts) - 1
    if counts and counts[i] == 0:
        i -= 1
    while i >= 0 and counts[i]:
        current += 1
        i -= 1
    best_date, best = max(days, key=lambda d: d[1]) if days else ("", 0)
    total = data["total"]
    level = int(math.sqrt(total / 4)) + 1           # 4 xp per level step, growing
    lo, hi = 4 * (level - 1) ** 2, 4 * level ** 2
    langs = {r["language"] for r in repos if r["language"]}
    stars = sum(r["stargazers_count"] for r in repos)
    return dict(total=total, level=level, xp=(total - lo) / (hi - lo), to_next=hi - total,
                longest=longest, current=current, best=best, best_date=best_date,
                active=sum(1 for c in counts if c), repos=len(repos), langs=len(langs), stars=stars)


def title(level):
    for lv, name in ((40, "Legendary Sorcerer"), (25, "Grandmaster"), (15, "Sorcerer"), (8, "Code Warrior"),
                     (4, "Apprentice"), (0, "Novice")):
        if level >= lv:
            return name


def achievements(s):
    return [
        ("✦", "First Blood", "1st commit", s["total"] >= 1),
        ("C", "Century", "100 contribs", s["total"] >= 100),
        ("⚡", "Grinder", "300 contribs", s["total"] >= 300),
        ("♛", "Unstoppable", "1000 contribs", s["total"] >= 1000),
        ("🔥", "On Fire", "7-day streak", s["longest"] >= 7),
        ("∞", "Marathon", "30-day streak", s["longest"] >= 30),
        ("✸", "Big Day", "20+ in a day", s["best"] >= 20),
        ("⚙", "Architect", "5+ repos", s["repos"] >= 5),
        ("◈", "Polyglot", "3+ languages", s["langs"] >= 3),
        ("★", "Rising Star", "earn a star", s["stars"] >= 1),
    ]


def fmt_date(d):
    try:
        return datetime.date.fromisoformat(d).strftime("%b %d")
    except ValueError:
        return d


def render(username, s):
    ach = achievements(s)
    got = sum(1 for a in ach if a[3])
    stat_cells = [("CONTRIBUTIONS", f"{s['total']:,}", "last 12 months", "#39d353"),
                  ("CURRENT STREAK", f"{s['current']}d", "keep it alive", "#f0b429"),
                  ("LONGEST STREAK", f"{s['longest']}d", "personal best", "#a371f7"),
                  ("BEST DAY", f"{s['best']}", fmt_date(s["best_date"]), "#58a6ff"),
                  ("ACTIVE DAYS", f"{s['active']}", "days with commits", "#39d353"),
                  ("REPOS", f"{s['repos']}", f"{s['langs']} languages", "#f0b429")]
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">
<defs>
  <linearGradient id="xp" x1="0" x2="1"><stop offset="0" stop-color="#39d353"/><stop offset="1" stop-color="#a371f7"/></linearGradient>
  <linearGradient id="gloss" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <radialGradient id="emb" cx=".5" cy=".4" r=".7"><stop offset="0" stop-color="#2a1a4a"/><stop offset="1" stop-color="#120a22"/></radialGradient>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <clipPath id="xpclip"><rect width="300" height="12" rx="6"/></clipPath>
</defs>
<style>
  .in {{ opacity: 0; animation: in .6s cubic-bezier(.2,1.3,.4,1) forwards; transform-box: fill-box; transform-origin: center; }}
  @keyframes in {{ from {{ opacity: 0; transform: translateY(14px) scale(.9); }} to {{ opacity: 1; transform: none; }} }}
  .fill {{ transform-box: fill-box; transform-origin: left center; transform: scaleX(0); animation: fill 1.6s cubic-bezier(.3,.8,.3,1) .6s forwards; }}
  @keyframes fill {{ to {{ transform: scaleX(1); }} }}
  .shine {{ animation: shine 3s ease-in-out 2s infinite; }}
  @keyframes shine {{ 0%, 50% {{ transform: translateX(-60px); }} 100% {{ transform: translateX(360px); }} }}
  .spin {{ transform-box: fill-box; transform-origin: center; animation: spin 14s linear infinite; }}
  @keyframes spin {{ to {{ transform: rotate(360deg); }} }}
  .badge {{ opacity: 0; transform-box: fill-box; transform-origin: center; animation: unlock .6s cubic-bezier(.2,1.6,.4,1) forwards; }}
  @keyframes unlock {{ 0% {{ opacity: 0; transform: scale(.2) rotate(-30deg); }} 100% {{ opacity: 1; transform: none; }} }}
  .glint {{ animation: glint 4s ease-in-out infinite; }}
  @keyframes glint {{ 0%, 80%, 100% {{ opacity: 0; }} 88% {{ opacity: .9; }} }}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="2"/>
<text x="28" y="42" fill="#e6edf3" font-size="20" font-weight="700" letter-spacing="3">PLAYER STATS</text>
<text x="{28 + 196}" y="42" fill="#8b949e" font-size="13">live from GitHub · updates every hour</text>
<text x="{W - 28}" y="42" fill="#8b949e" font-size="12" text-anchor="end">achievements {got}/{len(ach)}</text>
<line x1="28" y1="56" x2="{W - 28}" y2="56" stroke="#21262d"/>
''']
    # level emblem + XP
    ex, ey = 88, 128
    hexpts = " ".join(f"{ex + 46 * math.cos(math.radians(60 * i - 90)):.1f},{ey + 46 * math.sin(math.radians(60 * i - 90)):.1f}" for i in range(6))
    ring = " ".join(f"{ex + 56 * math.cos(math.radians(30 * i)):.1f},{ey + 56 * math.sin(math.radians(30 * i)):.1f}" for i in range(12))
    out.append(f'''<g class="in" style="animation-delay:.1s">
  <polygon class="spin" points="{ring}" fill="none" stroke="#a371f7" stroke-opacity=".45" stroke-width="1.5" stroke-dasharray="6 6"/>
  <polygon points="{hexpts}" fill="url(#emb)" stroke="#a371f7" stroke-width="2.5" filter="url(#glow)"/>
  <text x="{ex}" y="{ey - 10}" text-anchor="middle" fill="#a371f7" font-size="11" letter-spacing="2">LEVEL</text>
  <text x="{ex}" y="{ey + 22}" text-anchor="middle" fill="#f0e6ff" font-size="34" font-weight="900">{s["level"]}</text>
</g>
<g class="in" style="animation-delay:.25s">
  <text x="166" y="104" fill="#e6edf3" font-size="18" font-weight="700">{escape(username)}</text>
  <text x="166" y="124" fill="#a371f7" font-size="12" letter-spacing="1">class: {title(s["level"])}</text>
  <g transform="translate(166,138)">
    <rect width="300" height="12" rx="6" fill="#21262d"/>
    <g clip-path="url(#xpclip)"><rect class="fill" width="{300 * s["xp"]:.1f}" height="12" rx="6" fill="url(#xp)"/>
      <rect class="shine" x="-60" width="50" height="12" fill="url(#gloss)" opacity=".7"/></g>
  </g>
  <text x="166" y="170" fill="#8b949e" font-size="11">XP {round(s["xp"] * 100)}% · {s["to_next"]} contributions to level {s["level"] + 1}</text>
</g>''')
    # stat cells (3 x 2) on the right
    for i, (label, val, sub, col) in enumerate(stat_cells):
        cx, cy = 500 + (i % 3) * 120, 72 + (i // 3) * 64
        out.append(f'''<g class="in" style="animation-delay:{.4 + i * .1:.2f}s">
  <rect x="{cx}" y="{cy}" width="110" height="56" rx="8" fill="#11151c" stroke="#21262d"/>
  <rect x="{cx}" y="{cy + 8}" width="3" height="40" rx="1.5" fill="{col}"/>
  <text x="{cx + 12}" y="{cy + 17}" fill="#8b949e" font-size="8" letter-spacing="1">{label}</text>
  <text x="{cx + 12}" y="{cy + 38}" fill="#e6edf3" font-size="19" font-weight="800">{escape(val)}</text>
  <text x="{cx + 12}" y="{cy + 50}" fill="#6e7681" font-size="8.5">{escape(sub)}</text>
</g>''')
    # achievements row
    out.append(f'<text x="28" y="222" fill="#8b949e" font-size="11" letter-spacing="2">ACHIEVEMENTS</text>')
    bw = (W - 56 - 9 * 8) / 10
    for i, (icon, name, desc, ok) in enumerate(ach):
        bx, by = 28 + i * (bw + 8), 232
        col = "#f0b429" if ok else "#30363d"
        txt = "#e6edf3" if ok else "#484f58"
        delay = 1.2 + i * .12
        cxm = bx + bw / 2
        lock = "" if ok else f'<text x="{cxm}" y="{by + 35}" text-anchor="middle" font-size="13" fill="#484f58">🔒</text>'
        glint = (f'<circle class="glint" style="animation-delay:{i * .4:.1f}s" cx="{cxm + 10}" cy="{by + 17}" r="3" fill="#fff"/>' if ok else "")
        icon_el = (f'<text x="{cxm}" y="{by + 36}" text-anchor="middle" font-size="18" fill="{col}" font-weight="800" '
                   f'filter="url(#glow)">{icon}</text>' if ok else lock)
        out.append(f'''<g class="badge" style="animation-delay:{delay:.2f}s">
  <rect x="{bx:.1f}" y="{by}" width="{bw:.1f}" height="80" rx="9" fill="{'#1a1508' if ok else '#0b0f15'}" stroke="{col}" stroke-width="{1.6 if ok else 1}" {'' if ok else 'stroke-dasharray="4 3"'}/>
  <circle cx="{cxm:.1f}" cy="{by + 30}" r="17" fill="none" stroke="{col}" stroke-opacity="{.8 if ok else .4}" stroke-width="1.5"/>
  {icon_el}{glint}
  <text x="{cxm:.1f}" y="{by + 62}" text-anchor="middle" font-size="8.5" font-weight="700" fill="{txt}">{escape(name)}</text>
  <text x="{cxm:.1f}" y="{by + 73}" text-anchor="middle" font-size="7" fill="{'#8b949e' if ok else '#3d444d'}">{escape(desc)}</text>
</g>''')
    out.append("</svg>")
    return "\n".join(out)


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    username = sys.argv[1]
    data_path = sys.argv[2] if len(sys.argv) > 2 else "docs/data.json"
    out = sys.argv[3] if len(sys.argv) > 3 else "dist/stats.svg"
    data, repos = load(username, data_path)
    s = compute(data, repos)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(render(username, s))
    print("Wrote", out, s)


if __name__ == "__main__":
    main()
