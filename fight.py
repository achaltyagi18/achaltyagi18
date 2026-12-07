#!/usr/bin/env python3
"""OLD ME vs NEW ME: two stick figures fight in a loop. New me blocks, kicks,
combos, charges a purple uppercut and wins; old me respawns and it starts again.
Pure SVG + SMIL so it plays inside a GitHub README.

Usage: python fight.py [dist/fight.svg]
"""
import os, sys

W, H, GROUND = 860, 300, 262
SCALE = 1.22
HIP_Y = GROUND - 52 * SCALE    # thigh 26 + shin 26
DUR = 9.0                       # seconds per loop
EASE = ".45 0 .25 1"

# joint angles in degrees: sh/el = shoulder/elbow, hip/kn = hip/knee, F/B = front/back limb,
# positive = towards the opponent. lean tilts the upper body.
POSES = {
    "guard":    dict(shF=50, elF=100, shB=25, elB=110, hipF=18, knF=-15, hipB=-18, knB=-8, lean=4),
    "punchF":   dict(shF=88, elF=0, shB=20, elB=110, hipF=26, knF=-10, hipB=-26, knB=-5, lean=14),
    "punchB":   dict(shF=40, elF=100, shB=90, elB=0, hipF=26, knF=-10, hipB=-26, knB=-5, lean=16),
    "block":    dict(shF=72, elF=125, shB=62, elB=128, hipF=18, knF=-15, hipB=-20, knB=-10, lean=-6),
    "kickWind": dict(shF=30, elF=90, shB=-20, elB=60, hipF=78, knF=-95, hipB=-5, knB=-5, lean=-12),
    "kick":     dict(shF=20, elF=60, shB=-40, elB=30, hipF=100, knF=0, hipB=-6, knB=-4, lean=-22),
    "recoil":   dict(shF=-30, elF=30, shB=-55, elB=20, hipF=30, knF=-22, hipB=-12, knB=-15, lean=-24),
    "crouch":   dict(shF=-25, elF=40, shB=40, elB=100, hipF=48, knF=-72, hipB=-8, knB=-62, lean=18),
    "uppercut": dict(shF=168, elF=0, shB=10, elB=90, hipF=12, knF=-6, hipB=-32, knB=-42, lean=6),
    "launched": dict(shF=-60, elF=20, shB=-95, elB=10, hipF=40, knF=-30, hipB=12, knB=-22, lean=-60),
    "lying":    dict(shF=-20, elF=10, shB=15, elB=5, hipF=88, knF=0, hipB=80, knB=-4, lean=-88),
    "victory":  dict(shF=160, elF=12, shB=148, elB=14, hipF=12, knF=0, hipB=-12, knB=0, lean=0),
}

# (time 0..1, old pose, old x, old y, new pose, new x, new y)
TIMELINE = [
    (0.00, "guard", 300, 0, "guard", 560, 0),
    (0.06, "guard", 300, -3, "guard", 560, -3),
    (0.12, "guard", 330, 0, "guard", 540, 0),
    (0.17, "guard", 370, 0, "block", 470, 0),
    (0.21, "punchF", 395, 0, "block", 474, 0),
    (0.26, "guard", 375, 0, "guard", 470, 0),
    (0.31, "guard", 378, 0, "kickWind", 482, 0),
    (0.36, "recoil", 382, 0, "kick", 455, 0),
    (0.41, "recoil", 345, 0, "guard", 470, 0),
    (0.46, "guard", 350, 0, "guard", 440, 0),
    (0.50, "recoil", 335, 0, "punchF", 405, 0),
    (0.54, "recoil", 315, 0, "punchB", 395, 0),
    (0.59, "guard", 315, 0, "crouch", 380, 17),
    (0.66, "launched", 285, -44, "uppercut", 352, -26),
    (0.72, "launched", 235, -12, "guard", 362, 0),
    (0.76, "lying", 200, 56, "guard", 372, 0),
    (0.84, "lying", 200, 56, "victory", 400, -5),
    (0.90, "lying", 200, 56, "victory", 400, 0),
    (1.00, "guard", 300, 0, "guard", 560, 0),
]
KT = ";".join(f"{k[0]:.3f}" for k in TIMELINE)
SPL = ";".join([EASE] * (len(TIMELINE) - 1))


def anim_rot(values):
    return (f'<animateTransform attributeName="transform" type="rotate" values="{";".join(f"{v:g}" for v in values)}" '
            f'keyTimes="{KT}" calcMode="spline" keySplines="{SPL}" dur="{DUR}s" repeatCount="indefinite"/>')


def anim_move(xs, ys):
    return (f'<animateTransform attributeName="transform" type="translate" '
            f'values="{";".join(f"{x:g},{HIP_Y + y:g}" for x, y in zip(xs, ys))}" '
            f'keyTimes="{KT}" calcMode="spline" keySplines="{SPL}" dur="{DUR}s" repeatCount="indefinite"/>')


def limb(angles_upper, angles_lower, l1, l2, fist=False, up=False):
    """Two-segment limb hanging from the current origin. Angles: positive = forward (+x)."""
    sgn = -1
    end = f'<circle cy="{l2}" r="3.5"/>' if fist else ""
    return (f'<g>{anim_rot([sgn * a for a in angles_upper])}<line y2="{l1}"/>'
            f'<g transform="translate(0,{l1})"><g>{anim_rot([sgn * a for a in angles_lower])}'
            f'<line y2="{l2}"/>{end}</g></g></g>')


def figure(idx, mirror, cls):
    poses = [POSES[k[1 + idx * 3]] for k in TIMELINE]
    xs = [k[2 + idx * 3] for k in TIMELINE]
    ys = [k[3 + idx * 3] for k in TIMELINE]
    j = lambda name: [p[name] for p in poses]
    body = (f'{limb(j("hipB"), j("knB"), 26, 26)}{limb(j("hipF"), j("knF"), 26, 26)}'
            f'<g>{anim_rot(j("lean"))}<line y2="-50"/><circle cy="-64" r="12" class="head"/>'
            f'<g transform="translate(0,-44)">{limb(j("shB"), j("elB"), 24, 22, True)}'
            f'{limb(j("shF"), j("elF"), 24, 22, True)}</g></g>')
    inner = f'<g transform="scale({-SCALE if mirror else SCALE},{SCALE})">{body}</g>'
    return f'<g class="{cls}" transform="translate({xs[0]},{HIP_Y})">{anim_move(xs, ys)}{inner}</g>'


def flash(t0, t1, x, y, content, grow=1.6):
    """Show content around t0..t1 (loop fractions) with a pop."""
    kt = f"0;{t0:.3f};{t0 + .012:.3f};{t1:.3f};{t1 + .03:.3f};1"
    return (f'<g transform="translate({x},{y})"><g opacity="0">'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt}" dur="{DUR}s" repeatCount="indefinite"/>'
            f'<animateTransform attributeName="transform" type="scale" values=".2;.2;{grow};1;1.1;1.1" keyTimes="{kt}" '
            f'dur="{DUR}s" repeatCount="indefinite"/>{content}</g></g>')


def burst(color, r=26, spikes=10):
    import math
    pts = []
    for i in range(spikes * 2):
        rr = r if i % 2 == 0 else r * .45
        a = math.pi * i / spikes
        pts.append(f"{math.cos(a) * rr:.1f},{math.sin(a) * rr:.1f}")
    return f'<polygon points="{" ".join(pts)}" fill="{color}" opacity=".9"/>'


def word(text, color, size=22):
    return (f'<text text-anchor="middle" y="{size * .35:.0f}" font-size="{size}" font-weight="900" fill="{color}" '
            f'stroke="#0d1117" stroke-width="4" paint-order="stroke" font-style="italic">{text}</text>')


def hp_bar(x, y, mirror, values, keys, color):
    kt = ";".join(f"{k:.3f}" for k in keys)
    width = 250
    vals = ";".join(f"{width * v:g}" for v in values)
    tf = f'translate({x + width},{y}) scale(-1,1)' if mirror else f'translate({x},{y})'
    return (f'<g transform="{tf}"><rect width="{width}" height="10" rx="5" fill="#21262d"/>'
            f'<rect height="10" rx="5" fill="{color}" width="{width}">'
            f'<animate attributeName="width" values="{vals}" keyTimes="{kt}" dur="{DUR}s" repeatCount="indefinite"/></rect></g>')


def render():
    old_opacity = ('<animate attributeName="opacity" values="1;1;0;0;1" keyTimes="0;.92;.95;.97;1" '
                   f'dur="{DUR}s" repeatCount="indefinite"/>')
    charge_kt = "0;.56;.65;.67;1"
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">
<defs>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <radialGradient id="aura"><stop offset="0" stop-color="#c9a7ff" stop-opacity=".9"/><stop offset=".45" stop-color="#a371f7" stop-opacity=".45"/>
    <stop offset="1" stop-color="#a371f7" stop-opacity="0"/></radialGradient>
  <radialGradient id="spot" cy=".9" r=".7"><stop offset="0" stop-color="#a371f7" stop-opacity=".16"/><stop offset="1" stop-color="#a371f7" stop-opacity="0"/></radialGradient>
  <linearGradient id="newhp" x1="0" x2="1"><stop offset="0" stop-color="#39d353"/><stop offset="1" stop-color="#a371f7"/></linearGradient>
</defs>
<style>
  .old line, .old circle {{ stroke: #6e7681; stroke-width: 5; stroke-linecap: round; fill: #6e7681; }}
  .old .head {{ fill: #0d1117; }}
  .new line, .new circle {{ stroke: #d2b8ff; stroke-width: 5; stroke-linecap: round; fill: #d2b8ff; }}
  .new .head {{ fill: #1a1030; }}
  .new {{ filter: url(#glow); }}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="2"/>
<ellipse cx="{W / 2}" cy="{GROUND}" rx="{W / 2}" ry="120" fill="url(#spot)"/>
<line x1="40" y1="{GROUND}" x2="{W - 40}" y2="{GROUND}" stroke="#30363d" stroke-width="2"/>
''']
    for i in range(1, 12):     # floor grid fading out to the sides
        x = 40 + i * (W - 80) / 12
        parts.append(f'<line x1="{x:.0f}" y1="{GROUND}" x2="{x + (x - W / 2) * .25:.0f}" y2="{H - 14}" stroke="#161b22" stroke-width="1.5"/>')

    # names + health bars
    parts.append(f'''<text x="40" y="38" fill="#8b949e" font-size="17" font-weight="700" letter-spacing="2">OLD ME</text>
<text x="40" y="56" fill="#6e7681" font-size="11">v1.0 · hello world · copy-paste warrior</text>
<text x="{W - 40}" y="38" fill="#d2b8ff" font-size="17" font-weight="700" letter-spacing="2" text-anchor="end" filter="url(#glow)">NEW ME</text>
<text x="{W - 40}" y="56" fill="#a371f7" font-size="11" text-anchor="end">v2.0 · C++ · Python · FastAPI · Data</text>
<text x="{W / 2}" y="46" fill="#e6edf3" font-size="26" font-weight="900" text-anchor="middle" font-style="italic" letter-spacing="2">VS</text>
''')
    parts.append(hp_bar(40, 66, False, [1, 1, .7, .7, .5, .3, 0, 0, 1], [0, .355, .365, .495, .505, .545, .665, .96, 1], "#8b949e"))
    parts.append(hp_bar(W - 290, 66, True, [1, 1, .94, .94, 1], [0, .205, .215, .96, 1], "url(#newhp)"))

    # new me's purple charge around the fist before the uppercut
    parts.append(f'''<circle cx="0" cy="0" r="30" fill="url(#aura)" opacity="0">
  <animate attributeName="opacity" values="0;0;1;.9;0" keyTimes="{charge_kt}" dur="{DUR}s" repeatCount="indefinite"/>
  <animate attributeName="r" values="6;6;34;60;6" keyTimes="{charge_kt}" dur="{DUR}s" repeatCount="indefinite"/>
  <animateTransform attributeName="transform" type="translate" values="410,{HIP_Y + 10};410,{HIP_Y + 10};388,{HIP_Y - 4};330,{HIP_Y - 110};330,{HIP_Y - 110}" keyTimes="{charge_kt}" dur="{DUR}s" repeatCount="indefinite"/>
</circle>''')

    parts.append(f'<g class="old">{old_opacity}{figure(0, False, "old-fig")}</g>'.replace('class="old-fig"', ''))
    parts.append(f'<g class="new">{figure(1, True, "new-fig")}</g>'.replace('class="new-fig"', ''))

    # hit effects
    parts.append(flash(.205, .24, 448, HIP_Y - 36, burst("#58a6ff", 18, 8) + word("BLOCK", "#58a6ff", 14), 1.4))
    parts.append(flash(.355, .40, 400, HIP_Y - 28, burst("#f0b429", 30) + word("POW!", "#ffdf5d"), 1.7))
    parts.append(flash(.495, .525, 362, HIP_Y - 40, burst("#f85149", 22) + word("BAM", "#ff7b72", 18), 1.5))
    parts.append(flash(.535, .57, 350, HIP_Y - 30, burst("#f85149", 24) + word("BAM!", "#ff7b72", 20), 1.5))
    parts.append(flash(.655, .71, 318, HIP_Y - 90, burst("#a371f7", 44, 12) + word("BOOM!", "#f0e6ff", 30), 1.8))
    parts.append(flash(.76, .93, 250, 150, word("K.O.", "#f85149", 50), 1.5))
    parts.append(flash(.84, .93, 400, 92, word("LEVEL UP ▲", "#39d353", 16), 1.3))
    parts.append(f'<text x="{W / 2}" y="{H - 14}" fill="#484f58" font-size="11" text-anchor="middle">every commit makes the new me stronger</text>')
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dist/fight.svg"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(render())
    print("Wrote", out)
