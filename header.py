#!/usr/bin/env python3
"""Hero header: neon glitch name over a synthwave city with a moving grid floor,
and a terminal line that types out what I do. Edit NAME / LINES below.

Usage: python header.py [dist/header.svg]
"""
import os, random, sys
from xml.sax.saxutils import escape

NAME = "ACHAL TYAGI"
HANDLE = "@achaltyagi18"
LINES = [
    "building backends with FastAPI",
    "writing C++ and Python",
    "learning Data Science -> ML",
    "turning bugs into features",
    "leveling up every single day",
]
W, H = 860, 250
CW = 9.6                 # monospace character width at 16px
SLOT = 3.4               # seconds per typed line


def typing():
    total = SLOT * len(LINES)
    out = []
    for i, line in enumerate(LINES):
        n = len(line) + 2                       # "> " prefix
        x0 = W / 2 - n * CW / 2
        t0 = i * SLOT
        typ = [(t0 + k * .045, k * CW) for k in range(n + 1)]
        hold_end = t0 + SLOT - .35
        era = [(hold_end + k * .012, (n - k) * CW) for k in range(0, n + 1, 3)] + [(hold_end + .3, 0)]
        pts = [(0, 0)] + typ + era + [(total, 0)]
        pts = sorted({round(t, 3): w for t, w in pts}.items())
        kt = ";".join(f"{t / total:.4f}" for t, _ in pts)
        vals = ";".join(f"{w:.1f}" for _, w in pts)
        cur = ";".join(f"{x0 + w:.1f}" for _, w in pts)
        end = min(hold_end + .32, total - .01) / total
        vis_vals, vis = ("1;0;0", f"0;{end:.4f};1") if i == 0 else ("0;1;0;0", f"0;{t0 / total:.4f};{end:.4f};1")
        out.append(f'''<clipPath id="ty{i}"><rect x="{x0:.1f}" y="128" height="26" width="0">
  <animate attributeName="width" values="{vals}" keyTimes="{kt}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/></rect></clipPath>
<g opacity="0"><animate attributeName="opacity" values="{vis_vals}" keyTimes="{vis}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/>
  <text x="{x0:.1f}" y="147" clip-path="url(#ty{i})" class="term"><tspan fill="#a371f7">&gt; </tspan>{escape(line)}</text>
  <rect y="132" width="9" height="18" fill="#39d353" class="cursor"><animate attributeName="x" values="{cur}" keyTimes="{kt}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/></rect>
</g>''')
    return "\n".join(out)


def skyline(rng, x0, x1, base, color, lit):
    out, x = [], x0
    while x < x1:
        w, h = rng.randint(18, 40), rng.randint(25, 85)
        out.append(f'<rect x="{x}" y="{base - h}" width="{w}" height="{h}" fill="{color}"/>')
        for r in range(int((h - 8) / 9)):
            for c in range(int((w - 4) / 7)):
                if rng.random() < lit:
                    out.append(f'<rect x="{x + 3 + c * 7}" y="{base - h + 5 + r * 9}" width="3" height="4" fill="#39d353" opacity=".7"/>')
        x += w + rng.randint(1, 5)
    return "".join(out)


def render():
    rng = random.Random(18)
    stars = "".join(f'<circle cx="{rng.uniform(10, W - 10):.0f}" cy="{rng.uniform(8, 150):.0f}" r="{rng.choice([.8, 1, 1.3])}" '
                    f'fill="#c9d1d9" class="tw" style="animation-delay:{rng.uniform(0, 4):.1f}s"/>' for _ in range(70))
    horizon = 190
    floor = []
    for i in range(14):                                     # perspective grid lines fanning out
        x = W / 2 + (i - 6.5) * 70
        floor.append(f'<line x1="{W / 2 + (x - W / 2) * .08:.0f}" y1="{horizon}" x2="{W / 2 + (x - W / 2) * 2.2:.0f}" y2="{H}" />')
    rows = "".join(f'<line x1="0" x2="{W}" y1="{horizon + 2 ** (k / 1.6):.1f}" y2="{horizon + 2 ** (k / 1.6):.1f}"/>' for k in range(1, 10))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#05030c"/><stop offset=".75" stop-color="#140a26"/><stop offset="1" stop-color="#0d1117"/></linearGradient>
  <linearGradient id="sun" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#c9a7ff"/><stop offset=".55" stop-color="#a371f7"/><stop offset="1" stop-color="#39d353"/></linearGradient>
  <mask id="sunstripes"><rect width="{W}" height="{H}" fill="#fff"/>
    {"".join(f'<rect x="0" y="{170 + k * 7 + k * k * .5:.1f}" width="{W}" height="{1.5 + k * .9:.1f}" fill="#000"/>' for k in range(6))}</mask>
  <filter id="glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="4" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="soft"><feGaussianBlur stdDeviation="18"/></filter>
  <clipPath id="card"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14"/></clipPath>
</defs>
<style>
  .tw {{ animation: tw 3.2s ease-in-out infinite; }}
  @keyframes tw {{ 50% {{ opacity: .15; }} }}
  .floor line {{ stroke: #a371f7; stroke-opacity: .35; stroke-width: 1; }}
  .rows {{ animation: rows 1.6s linear infinite; }}
  .rows line {{ stroke: #39d353; stroke-opacity: .28; stroke-width: 1; }}
  @keyframes rows {{ from {{ transform: translateY(-6px); }} to {{ transform: translateY(0); }} }}
  .name {{ font-size: 50px; font-weight: 900; letter-spacing: 9px; }}
  .g1 {{ animation: g1 4s steps(1) infinite; }}
  .g2 {{ animation: g2 4s steps(1) infinite; }}
  @keyframes g1 {{ 0%, 88%, 100% {{ transform: translate(0, 0); opacity: 0; }} 89% {{ transform: translate(-5px, 1px); opacity: .9; }}
                   91% {{ transform: translate(4px, -1px); opacity: .9; }} 93% {{ transform: translate(-2px, 0); opacity: .9; }} 95% {{ opacity: 0; }} }}
  @keyframes g2 {{ 0%, 88%, 100% {{ transform: translate(0, 0); opacity: 0; }} 89% {{ transform: translate(5px, -1px); opacity: .9; }}
                   91% {{ transform: translate(-4px, 1px); opacity: .9; }} 93% {{ transform: translate(3px, 0); opacity: .9; }} 95% {{ opacity: 0; }} }}
  .flick {{ animation: flick 4s steps(1) infinite; }}
  @keyframes flick {{ 0%, 88%, 96%, 100% {{ opacity: 1; }} 90% {{ opacity: .55; }} 92% {{ opacity: 1; }} 94% {{ opacity: .7; }} }}
  .term {{ font-size: 16px; fill: #e6edf3; }}
  .cursor {{ animation: blink .8s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  .pulse {{ animation: pulse 3s ease-in-out infinite; transform-box: fill-box; transform-origin: center; }}
  @keyframes pulse {{ 50% {{ opacity: .55; transform: scale(1.06); }} }}
  .intro {{ opacity: 0; animation: intro 1s ease-out .2s forwards; }}
  @keyframes intro {{ from {{ opacity: 0; transform: translateY(10px); }} to {{ opacity: 1; transform: translateY(0); }} }}
</style>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#sky)"/>
{stars}
<circle cx="{W / 2}" cy="{horizon - 4}" r="92" fill="#a371f7" opacity=".35" filter="url(#soft)" class="pulse"/>
<circle cx="{W / 2}" cy="{horizon - 4}" r="72" fill="url(#sun)" mask="url(#sunstripes)" opacity=".9"/>
{skyline(rng, -10, 330, horizon, "#0b0716", .25)}
{skyline(rng, 530, W + 10, horizon, "#0b0716", .25)}
<rect y="{horizon}" width="{W}" height="{H - horizon}" fill="#07040f"/>
<g class="floor">{"".join(floor)}</g>
<g class="rows">{rows}</g>
<line x1="0" x2="{W}" y1="{horizon}" y2="{horizon}" stroke="#c9a7ff" stroke-width="1.5" opacity=".8"/>
<g class="intro">
  <text x="{W / 2}" y="92" text-anchor="middle" class="name g1" fill="#39d353">{NAME}</text>
  <text x="{W / 2}" y="92" text-anchor="middle" class="name g2" fill="#a371f7">{NAME}</text>
  <text x="{W / 2}" y="92" text-anchor="middle" class="name flick" fill="#f0e6ff" filter="url(#glow)">{NAME}</text>
  <text x="{W / 2}" y="116" text-anchor="middle" font-size="13" fill="#8b949e" letter-spacing="4">{HANDLE} · PLAYER ONE</text>
</g>
{typing()}
<text x="22" y="236" font-size="10" fill="#6e7681">● online</text>
<text x="{W - 22}" y="236" font-size="10" fill="#6e7681" text-anchor="end">v2.0 · build passing</text>
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="none" stroke="#30363d" stroke-width="2"/>
</svg>'''


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dist/header.svg"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(render())
    print("Wrote", out)
