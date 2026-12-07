#!/usr/bin/env python3
"""Skill inventory: a panel slides in, then each skill pops into a slot and its
XP bar fills up. Edit SKILLS below to change names, levels or status.

Usage: python skills.py [dist/skills.svg]
"""
import math, os, sys
from xml.sax.saxutils import escape

# name, category, progress 0..1, status, gem colour, gem text
SKILLS = [
    ("C++", "Languages", .80, "MAIN", "#f34b7d", "C++"),
    ("Python", "Languages", .85, "MAIN", "#3572A5", "Py"),
    ("FastAPI", "Backend", .70, "WORKING ON", "#059989", "API"),
    ("Data Science", "Data / ML", .60, "LEARNING", "#DA5B0B", "DS"),
    ("Computer Networks", "CS Core", .65, "WORKED ON", "#58a6ff", "CN"),
    ("DBMS", "CS Core", .70, "WORKED ON", "#e3b341", "DB"),
]
NOW = "Data Science → Machine Learning"
STATUS = {"MAIN": "#f0b429", "WORKING ON": "#a371f7", "LEARNING": "#39d353", "WORKED ON": "#58a6ff"}

W, COLS, PAD, GAP, CW, CH, TOP = 860, 3, 28, 14, 258, 106, 78
BAR = 150


def hexagon(cx, cy, r):
    return " ".join(f"{cx + r * math.cos(math.radians(60 * i - 90)):.1f},{cy + r * math.sin(math.radians(60 * i - 90)):.1f}"
                    for i in range(6))


def render():
    rows = math.ceil(len(SKILLS) / COLS)
    H = TOP + rows * CH + (rows - 1) * GAP + 64
    out = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">
<style>
  .panel {{ transform: translateX({W}px); animation: slide .9s cubic-bezier(.2,.9,.25,1) .2s forwards; }}
  @keyframes slide {{ to {{ transform: translateX(0); }} }}
  .card {{ transform-box: fill-box; transform-origin: center; opacity: 0; transform: scale(.3);
          animation: pop .55s cubic-bezier(.2,1.6,.4,1) forwards; }}
  @keyframes pop {{ 60% {{ opacity: 1; }} 100% {{ opacity: 1; transform: scale(1); }} }}
  .fill {{ transform-box: fill-box; transform-origin: left center; transform: scaleX(0);
          animation: fill 1.3s cubic-bezier(.3,.8,.3,1) forwards; }}
  @keyframes fill {{ to {{ transform: scaleX(1); }} }}
  .shine {{ animation: shine 2.8s ease-in-out infinite; }}
  @keyframes shine {{ 0%, 50% {{ transform: translateX(-40px); }} 100% {{ transform: translateX({BAR + 40}px); }} }}
  .fade {{ opacity: 0; animation: fadein .5s ease forwards; }}
  @keyframes fadein {{ to {{ opacity: 1; }} }}
  .gem {{ transform-box: fill-box; transform-origin: center; animation: bob 2.4s ease-in-out infinite; }}
  @keyframes bob {{ 50% {{ transform: translateY(-3px); }} }}
  .blink {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  .pulse {{ animation: pulse 1.6s ease-in-out infinite; }}
  @keyframes pulse {{ 50% {{ opacity: .25; }} }}
</style>
<defs>
  <radialGradient id="cardbg" cx=".3" cy=".3" r=".9"><stop offset="0" stop-color="#1c2230"/><stop offset="1" stop-color="#11151c"/></radialGradient>
  <linearGradient id="gloss" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/>
    <stop offset=".5" stop-color="#fff" stop-opacity=".45"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
  <clipPath id="barclip"><rect width="{BAR}" height="8" rx="4"/></clipPath>
</defs>
<g class="panel">
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="2"/>
<text x="{PAD}" y="42" fill="#e6edf3" font-size="20" font-weight="700" letter-spacing="3">SKILL INVENTORY</text>
<text x="{PAD + 252}" y="42" fill="#8b949e" font-size="13">what I know &amp; what I'm grinding</text>
<circle class="pulse" cx="{W - PAD - 128}" cy="37" r="4" fill="#39d353"/>
<text x="{W - PAD}" y="42" fill="#8b949e" font-size="12" text-anchor="end">leveling up…</text>
<line x1="{PAD}" y1="56" x2="{W - PAD}" y2="56" stroke="#21262d"/>
''']
    for i, (name, cat, p, status, gc, gt) in enumerate(SKILLS):
        col, row = i % COLS, i // COLS
        x, y = PAD + col * (CW + GAP), TOP + row * (CH + GAP)
        d = 1.0 + i * .15
        sc = STATUS[status]
        gx, gy = x + 40, y + CH / 2
        bx, by = x + 80, y + 66
        lv = round(p * 10)
        out.append(f'''<g class="card" style="animation-delay:{d:.2f}s">
  <rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="10" fill="url(#cardbg)" stroke="{sc}" stroke-opacity=".75" stroke-width="1.5"/>
  <g class="gem" style="animation-delay:{i * .3:.1f}s">
    <circle cx="{gx}" cy="{gy}" r="26" fill="{gc}" opacity=".16"/>
    <polygon points="{hexagon(gx, gy, 22)}" fill="{gc}" stroke="#fff" stroke-opacity=".35" stroke-width="1.5"/>
    <polygon points="{hexagon(gx, gy - 4, 11)}" fill="#fff" opacity=".16"/>
    <text x="{gx}" y="{gy + 5}" fill="#fff" font-size="{13 if len(gt) < 3 else 11}" font-weight="700" text-anchor="middle">{escape(gt)}</text>
  </g>
  <text x="{bx}" y="{y + 30}" fill="#e6edf3" font-size="13.5" font-weight="700">{escape(name)}</text>
  <text x="{bx}" y="{y + 47}" fill="#8b949e" font-size="10">{escape(cat)}</text>
  <text x="{x + CW - 12}" y="{by + 26}" fill="{sc}" font-size="8.5" letter-spacing="1.2" text-anchor="end">{status}</text>
  <g transform="translate({bx},{by})">
    <rect width="{BAR}" height="8" rx="4" fill="#21262d"/>
    <g clip-path="url(#barclip)">
      <rect class="fill" style="animation-delay:{d + .35:.2f}s" width="{BAR * p:.1f}" height="8" rx="4" fill="{sc}"/>
      <rect class="shine" style="animation-delay:{d + 1.5:.2f}s" x="-40" width="34" height="8" fill="url(#gloss)" opacity=".7"/>
    </g>
  </g>
  <text class="fade" style="animation-delay:{d + 1.1:.2f}s" x="{bx}" y="{by + 26}" fill="#8b949e" font-size="10">LV {lv} · {round(p * 100)}% XP</text>
</g>''')
    fy = H - 26
    out.append(f'''<text class="fade" style="animation-delay:{1.0 + len(SKILLS) * .15 + 1.2:.2f}s" x="{PAD}" y="{fy}" font-size="12.5" fill="#8b949e">▶ currently grinding: <tspan fill="#39d353" font-weight="700">{escape(NOW)}</tspan><tspan class="blink" fill="#39d353"> ▌</tspan></text>
<text class="fade" style="animation-delay:{1.0 + len(SKILLS) * .15 + 1.4:.2f}s" x="{W - PAD}" y="{fy}" font-size="11" fill="#484f58" text-anchor="end">+XP every day</text>
</g>
</svg>''')
    return "\n".join(out)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dist/skills.svg"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(render())
    print("Wrote", out)
