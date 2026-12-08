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
        out.append(f'''<clipPath id="ty{i}"><rect x="{x0:.1f}" y="136" height="26" width="0">
  <animate attributeName="width" values="{vals}" keyTimes="{kt}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/></rect></clipPath>
<g opacity="0"><animate attributeName="opacity" values="{vis_vals}" keyTimes="{vis}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/>
  <text x="{x0:.1f}" y="155" clip-path="url(#ty{i})" class="term"><tspan fill="#a371f7">&gt; </tspan>{escape(line)}</text>
  <rect y="140" width="9" height="18" fill="#39d353" class="cursor"><animate attributeName="x" values="{cur}" keyTimes="{kt}" calcMode="discrete" dur="{total}s" repeatCount="indefinite"/></rect>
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


def blackhole(cx, cy):
    """A realistic (Gargantua-style) black hole: a thin edge-on accretion disk crossing
    in front of the shadow, the far side of the disk lensed into a bright halo over the
    top and a thinner arc underneath, a razor photon ring, Doppler-bright left side, and
    turbulent streaks flowing round the disk."""
    R = 46                                        # shadow radius

    def streaks(clip, n0):
        out = []
        rng = random.Random(n0)
        for k in range(9):
            rx = rng.uniform(70, 300); ry = rx * .045 + rng.uniform(0, 2)
            per = 3.1416 * (3 * (rx + ry) - ((3 * rx + ry) * (rx + 3 * ry)) ** .5)
            d1, g1, d2 = rng.uniform(20, 90), rng.uniform(10, 50), rng.uniform(5, 30)
            dur = rx / 55
            out.append(f'<ellipse rx="{rx:.0f}" ry="{ry:.1f}" fill="none" stroke="url(#doppler)" stroke-width="{rng.uniform(.8, 2.2):.1f}" '
                       f'stroke-dasharray="{d1:.0f} {g1:.0f} {d2:.0f} {g1 / 2:.0f}" opacity="{rng.uniform(.5, .95):.2f}">'
                       f'<animate attributeName="stroke-dashoffset" from="0" to="{-per:.0f}" dur="{dur:.1f}s" repeatCount="indefinite"/></ellipse>')
        return f'<g clip-path="url(#{clip})">{"".join(out)}</g>'

    def arc(rx, ry, top, w, op, dur, blur):
        sweep = 1 if top else 0
        d = f"M{-rx},0 A{rx},{ry} 0 0 {sweep} {rx},0"
        flip = "" if top else ' transform="scale(1,-1)"'
        return (f'<path d="M{-rx},0 A{rx},{ry} 0 0 1 {rx},0"{flip} fill="none" stroke="url(#doppler)" stroke-width="{w}" '
                f'opacity="{op}" filter="url(#{blur})" stroke-linecap="round"/>'
                f'<path d="M{-rx},0 A{rx},{ry} 0 0 1 {rx},0"{flip} fill="none" stroke="#fff6e0" stroke-width="{w / 4:.1f}" '
                f'stroke-dasharray="14 6 30 9" opacity="{op}" stroke-linecap="round">'
                f'<animate attributeName="stroke-dashoffset" from="0" to="-118" dur="{dur}s" repeatCount="indefinite"/></path>')

    return f'''<g transform="translate({cx},{cy})">
  <ellipse rx="330" ry="120" fill="url(#bhaura)" class="breathe"/>
  <!-- far half of the flat disk, behind the hole -->
  <ellipse rx="300" ry="13" fill="url(#diskfill)" clip-path="url(#bhback)" opacity=".85"/>
  {streaks("bhback", 3)}
  <!-- lensed image of the disk's far side: halo over the top, thin arc beneath -->
  {arc(R + 22, R + 26, True, 16, .95, 2.4, "bhsoft")}
  {arc(R + 9, R + 10, True, 6, .9, 1.6, "bhglow")}
  {arc(R + 8, R + 8, False, 4, .7, 1.8, "bhglow")}
  <circle r="{R + 1.6}" fill="none" stroke="#fffaf0" stroke-width="1.3" opacity=".95" class="flickr"/>
  <circle r="{R}" fill="#000"/>
  <!-- near half of the flat disk, crossing in front of the shadow -->
  <ellipse rx="300" ry="13" fill="url(#diskfill)" clip-path="url(#bhfront)"/>
  <ellipse rx="300" ry="4" fill="url(#diskcore)" class="flickr"/>
  {streaks("bhfront", 9)}
</g>'''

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
  <radialGradient id="bhaura"><stop offset="0" stop-color="#ffb35c" stop-opacity=".28"/><stop offset=".35" stop-color="#ff7b39" stop-opacity=".1"/><stop offset="1" stop-color="#ff7b39" stop-opacity="0"/></radialGradient>
  <linearGradient id="doppler" gradientUnits="userSpaceOnUse" x1="-300" x2="300" y1="0" y2="0"><stop offset="0" stop-color="#ffd9a0" stop-opacity="0"/><stop offset=".25" stop-color="#ffffff"/><stop offset=".45" stop-color="#ffe7b8"/><stop offset=".7" stop-color="#ff9a3c"/><stop offset="1" stop-color="#b3471a" stop-opacity="0"/></linearGradient>
  <linearGradient id="diskfill" gradientUnits="userSpaceOnUse" x1="-300" x2="300" y1="0" y2="0"><stop offset="0" stop-color="#ff9a3c" stop-opacity="0"/><stop offset=".3" stop-color="#ffe2b0" stop-opacity=".9"/><stop offset=".5" stop-color="#ffc277" stop-opacity=".85"/><stop offset=".72" stop-color="#e0701f" stop-opacity=".6"/><stop offset="1" stop-color="#7a2a0c" stop-opacity="0"/></linearGradient>
  <linearGradient id="diskcore" gradientUnits="userSpaceOnUse" x1="-300" x2="300" y1="0" y2="0"><stop offset=".08" stop-color="#fff" stop-opacity="0"/><stop offset=".35" stop-color="#fff"/><stop offset=".6" stop-color="#fff3d6" stop-opacity=".8"/><stop offset=".92" stop-color="#ffb35c" stop-opacity="0"/></linearGradient>
  <clipPath id="bhback"><rect x="-340" y="-40" width="680" height="40"/></clipPath>
  <clipPath id="bhfront"><rect x="-340" y="0" width="680" height="40"/></clipPath>
  <filter id="bhsoft" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="4"/></filter>
  <filter id="bhglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.2" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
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
  .breathe {{ animation: breathe 5s ease-in-out infinite; }}
  @keyframes breathe {{ 50% {{ opacity: .6; }} }}
  .flickr {{ animation: flickr 2.4s ease-in-out infinite; }}
  @keyframes flickr {{ 50% {{ opacity: .45; }} }}
  .term {{ font-size: 16px; fill: #e6edf3; stroke: #05030c; stroke-width: 4px; paint-order: stroke; }}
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
{skyline(rng, -10, 330, horizon, "#0b0716", .25)}
{skyline(rng, 530, W + 10, horizon, "#0b0716", .25)}
<rect y="{horizon}" width="{W}" height="{H - horizon}" fill="#07040f"/>
<g class="floor">{"".join(floor)}</g>
<g class="rows">{rows}</g>
<line x1="0" x2="{W}" y1="{horizon}" y2="{horizon}" stroke="#c9a7ff" stroke-width="1.5" opacity=".8"/>
{blackhole(W / 2, 98)}
<g class="intro">
  <text x="{W / 2}" y="92" text-anchor="middle" class="name g1" fill="#39d353">{NAME}</text>
  <text x="{W / 2}" y="92" text-anchor="middle" class="name g2" fill="#a371f7">{NAME}</text>
  <text x="{W / 2}" y="92" text-anchor="middle" class="name flick" fill="#f0e6ff" filter="url(#glow)">{NAME}</text>
  <text x="{W / 2}" y="124" text-anchor="middle" font-size="13" fill="#e6edf3" letter-spacing="4" stroke="#05030c" stroke-width="4" paint-order="stroke" fill-opacity="1">{HANDLE} · PLAYER ONE</text>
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
