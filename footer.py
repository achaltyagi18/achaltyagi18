#!/usr/bin/env python3
"""Arcade footer: THANKS FOR PLAYING + a CONTINUE? countdown, a waving stick
figure, scanlines and a little skyline. Usage: python footer.py [dist/footer.svg]"""
import os, random, sys

W, H = 860, 170
HANDLE = "achaltyagi18"


def countdown():
    out = []
    for i, n in enumerate(range(9, -1, -1)):
        a, b = i / 10, (i + 1) / 10
        vals, kt = ("1;0;0", f"0;{b:.2f};1") if i == 0 else ("0;1;0;0", f"0;{a:.2f};{b:.2f};1")
        out.append(f'<text x="{W / 2 + 118}" y="78" font-size="34" font-weight="900" fill="#f0b429" text-anchor="middle" '
                   f'filter="url(#glow)" opacity="{1 if i == 0 else 0}"><animate attributeName="opacity" values="{vals}" '
                   f'keyTimes="{kt}" calcMode="discrete" dur="10s" repeatCount="indefinite"/>{n}</text>')
    return "".join(out)


def skyline():
    rng, out, x = random.Random(5), [], -5
    while x < W + 5:
        w, h = rng.randint(16, 34), rng.randint(14, 40)
        out.append(f'<rect x="{x}" y="{H - h}" width="{w}" height="{h}" fill="#0b1310"/>')
        for r in range(int((h - 6) / 8)):
            for c in range(int((w - 4) / 6)):
                if rng.random() < .3:
                    out.append(f'<rect x="{x + 3 + c * 6}" y="{H - h + 4 + r * 8}" width="2.5" height="3.5" fill="#39d353" opacity=".6"/>')
        x += w + rng.randint(1, 4)
    return "".join(out)


def waver(x, y, color, cls):
    """A small stick figure waving one arm."""
    return f'''<g transform="translate({x},{y})" stroke="{color}" stroke-width="3.5" stroke-linecap="round" fill="none" class="{cls}">
  <circle cy="-46" r="8" fill="#0d1117"/><line y1="-38" y2="-12"/>
  <line y1="-12" x2="-8" y2="6"/><line y1="-12" x2="8" y2="6"/>
  <line y1="-32" x2="-12" y2="-20"/>
  <g class="wave"><line y1="-32" x2="12" y2="-46"/></g>
</g>'''


def render():
    lines = "".join(f'<rect y="{y}" width="{W}" height="1" fill="#000" opacity=".25"/>' for y in range(0, H, 3))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">
<defs>
  <filter id="glow" x="-30%" y="-60%" width="160%" height="220%"><feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#120a22"/></linearGradient>
  <clipPath id="card"><rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14"/></clipPath>
</defs>
<style>
  .blink {{ animation: blink 1s steps(1) infinite; }}
  @keyframes blink {{ 50% {{ opacity: 0; }} }}
  .wave {{ transform-origin: 0 -32px; animation: wave .9s ease-in-out infinite alternate; }}
  @keyframes wave {{ from {{ transform: rotate(-20deg); }} to {{ transform: rotate(25deg); }} }}
  .bob {{ animation: bob 2s ease-in-out infinite; }}
  @keyframes bob {{ 50% {{ transform: translateY(-4px); }} }}
  .coin {{ transform-box: fill-box; transform-origin: center; animation: coin 1.6s linear infinite; }}
  @keyframes coin {{ 0% {{ transform: scaleX(1); }} 50% {{ transform: scaleX(.1); }} 100% {{ transform: scaleX(1); }} }}
</style>
<g clip-path="url(#card)">
<rect width="{W}" height="{H}" fill="url(#bg)"/>
{skyline()}
<text x="{W / 2}" y="44" text-anchor="middle" font-size="15" letter-spacing="6" fill="#8b949e">THANKS FOR PLAYING</text>
<text x="{W / 2 - 30}" y="78" text-anchor="middle" font-size="34" font-weight="900" letter-spacing="4" fill="#f0e6ff" filter="url(#glow)">CONTINUE?</text>
{countdown()}
<text x="{W / 2}" y="108" text-anchor="middle" font-size="12" fill="#39d353" class="blink">▶ PRESS START · follow @{HANDLE}</text>
<text x="{W / 2}" y="128" text-anchor="middle" font-size="11" fill="#6e7681">★ star a repo to save your progress</text>
<g transform="translate(130,72)"><circle class="coin" r="13" fill="#f0b429" stroke="#9e6a03" stroke-width="2"/></g>
<text x="130" y="104" text-anchor="middle" font-size="9" fill="#f0b429" class="blink">INSERT COIN</text>
<g class="bob">{waver(W - 130, 104, "#d2b8ff", "")}</g>
{lines}
</g>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="none" stroke="#30363d" stroke-width="2"/>
</svg>'''


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dist/footer.svg"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(render())
    print("Wrote", out)
