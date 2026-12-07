#!/usr/bin/env python3
"""OLD ME (giant adapting bug-beast) vs NEW ME (sorcerer) - an original fight
that loops forever. The beast's gear halo clanks each time it adapts: first it
adapts to new me's barrier and smashes through, then to the kick combo. New me
finishes with blue + red fused into a purple beam before it can adapt again.
Pure SVG + SMIL so it plays inside a GitHub README.

Usage: python fight.py [dist/fight.svg]
"""
import math, os, sys

W, H, GROUND = 860, 350, 318
DUR = 11.0
SNAP = ".15 .7 .3 1"
BEAST_S, SORC_S = 1.6, 1.22
BEAST_HIP = GROUND - 52 * BEAST_S
SORC_HIP = GROUND - 52 * SORC_S

P = lambda shF, elF, shB, elB, hipF, knF, hipB, knB, lean: dict(
    shF=shF, elF=elF, shB=shB, elB=elB, hipF=hipF, knF=knF, hipB=hipB, knB=knB, lean=lean)
POSES = {
    "guard":      P(50, 100, 25, 110, 18, -15, -18, -8, 4),
    "float":      P(35, 70, 20, 80, 14, -30, -6, -40, 2),
    "jab":        P(90, 0, 20, 110, 26, -10, -26, -5, 14),
    "cross":      P(40, 100, 92, 0, 26, -10, -26, -5, 18),
    "cast":       P(92, 0, 30, 90, 14, -30, -6, -40, 6),
    "castB":      P(35, 80, 94, 0, 14, -30, -6, -40, 8),
    "block":      P(72, 125, 62, 128, 18, -15, -20, -10, -6),
    "roundhouse": P(30, 80, -30, 60, 135, -5, -8, -4, -38),
    "kick":       P(20, 60, -40, 30, 100, 0, -6, -4, -22),
    "stagger":    P(-15, 50, -45, 40, 10, -20, -30, -15, -14),
    "pulled":     P(80, 10, 70, 20, 40, -10, -40, -10, 20),
    "recoil":     P(-30, 30, -55, 20, 30, -22, -12, -15, -24),
    "launched":   P(-60, 20, -95, 10, 40, -30, 12, -22, -60),
    "lying":      P(-20, 10, 15, 5, 88, 0, 80, -4, -88),
    "crouch":     P(-25, 40, 40, 100, 48, -72, -8, -62, 18),
    "roar":       P(-40, 60, -50, 70, 30, -15, -30, -15, -14),
    "smash":      P(100, 10, 40, 100, 30, -12, -30, -6, 26),
    "tuck":       P(70, 120, 60, 120, 110, -130, 95, -125, 10),
    "jumpKick":   P(40, 90, -50, 40, 100, 0, -30, -110, -18),
    "charge":     P(120, 40, 120, 40, 10, -40, -10, -45, -4),
    "victory":    P(160, 12, 148, 14, 12, 0, -12, 0, 0),
}

# (seconds, beast pose, x, y, sorcerer pose, x, y, sorcerer spin)
TL = [
    (0.00, "guard", 230, 0, "float", 610, -10, 0),
    (0.45, "roar", 235, 0, "float", 610, -16, 0),
    (0.70, "guard", 360, 0, "float", 610, -10, 0),
    (0.85, "jab", 425, 0, "float", 612, -10, 0),          # stopped by the barrier
    (1.00, "cross", 430, 0, "float", 612, -12, 0),
    (1.15, "kick", 435, 0, "float", 612, -10, 0),
    (1.30, "guard", 420, 0, "cast", 606, -10, 0),          # blue: pull
    (1.50, "pulled", 470, 0, "float", 610, -10, 0),
    (1.62, "pulled", 478, 0, "castB", 600, -10, 0),        # red: push
    (1.74, "launched", 360, -40, "float", 606, -10, 0),
    (1.98, "recoil", 250, 0, "float", 610, -12, 0),
    (2.30, "guard", 245, 0, "float", 610, -10, 0),
    (2.45, "roar", 245, 0, "float", 610, -10, 0),          # gear clanks: ADAPTED
    (2.75, "guard", 400, 0, "float", 610, -10, 0),
    (2.88, "smash", 455, 0, "block", 612, -6, 0),          # smashes through the barrier
    (3.00, "smash", 462, 0, "launched", 690, -40, 0),
    (3.25, "guard", 455, 0, "lying", 745, 56, 0),
    (3.65, "guard", 470, 0, "crouch", 735, 17, 0),
    (3.95, "guard", 480, 0, "guard", 700, 0, 0),
    (4.10, "guard", 480, 0, "jumpKick", 640, -40, 0),
    (4.24, "recoil", 455, 0, "jumpKick", 600, -22, 0),     # flying kick
    (4.38, "guard", 465, 0, "jab", 585, 0, 0),
    (4.50, "recoil", 450, 0, "cross", 578, 0, 0),
    (4.66, "block", 455, 0, "roundhouse", 585, 0, 0),      # gear clanks again: blocks
    (4.82, "jab", 480, 0, "tuck", 650, -60, -180),         # backflip escape
    (5.02, "guard", 470, 0, "charge", 700, -40, -360),
    (5.04, "guard", 470, 0, "charge", 700, -40, 0),
    (6.30, "roar", 465, 0, "charge", 700, -44, 0),         # blue + red -> purple
    (6.55, "roar", 465, 0, "cast", 696, -40, 0),           # purple beam
    (6.80, "launched", 330, -50, "cast", 700, -40, 0),
    (7.15, "lying", 250, 70, "float", 680, -20, 0),
    (7.50, "lying", 250, 70, "guard", 640, 0, 0),
    (8.00, "lying", 250, 70, "victory", 630, -5, 0),
    (9.50, "lying", 250, 70, "victory", 630, 0, 0),
    (9.80, "lying", 250, 70, "float", 620, -8, 0),
    (10.4, "guard", 230, 0, "float", 612, -10, 0),
    (11.0, "guard", 230, 0, "float", 610, -10, 0),
]
KT = ";".join(f"{k[0] / DUR:.4f}" for k in TL)
SPL = ";".join([SNAP] * (len(TL) - 1))


def smil(kind, values, begin=0):
    b = f' begin="{begin}s"' if begin else ""
    return (f'<animateTransform attributeName="transform" type="{kind}" values="{values}" keyTimes="{KT}" '
            f'calcMode="spline" keySplines="{SPL}" dur="{DUR}s" repeatCount="indefinite"{b}/>')


def rot(angles, begin, cy=0):
    return smil("rotate", ";".join(f"{a:g} 0 {cy}" if cy else f"{a:g}" for a in angles), begin)


def limb(up, low, l1, l2, begin, fist=False):
    end = f'<circle cy="{l2}" r="3.5"/>' if fist else ""
    return (f'<g>{rot([-a for a in up], begin)}<line y2="{l1}"/>'
            f'<g transform="translate(0,{l1})"><g>{rot([-a for a in low], begin)}<line y2="{l2}"/>{end}</g></g></g>')


def figure(idx, mirror, scale, hip, extra="", begin=0):
    o = 0 if idx == 0 else 3
    poses = [POSES[k[1 + o]] for k in TL]
    j = lambda n: [p[n] for p in poses]
    move = ";".join(f"{k[2 + o]:g},{hip + k[3 + o]:g}" for k in TL)
    spin = [k[7] if idx else 0 for k in TL]
    body = (f'{limb(j("hipB"), j("knB"), 26, 26, begin)}{limb(j("hipF"), j("knF"), 26, 26, begin)}'
            f'<g>{rot(j("lean"), begin)}<line y2="-50"/><circle cy="-64" r="12" class="head"/>{extra}'
            f'<g transform="translate(0,-44)">{limb(j("shB"), j("elB"), 24, 22, begin, True)}'
            f'{limb(j("shF"), j("elF"), 24, 22, begin, True)}</g></g>')
    sx = -scale if mirror else scale
    spin_g = f'<g>{rot(spin, begin, -26)}{body}</g>' if idx else body
    return (f'<g transform="translate({TL[0][2 + o]},{hip})">{smil("translate", move, begin)}'
            f'<g transform="scale({sx},{scale})">{spin_g}</g></g>')


def anim(attr, pts, extra=""):
    """pts: (seconds, value). Linear between points."""
    kt = ";".join(f"{t / DUR:.4f}" for t, _ in pts)
    vals = ";".join(str(v) for _, v in pts)
    return f'<animate attributeName="{attr}" values="{vals}" keyTimes="{kt}" dur="{DUR}s" repeatCount="indefinite"{extra}/>'


def anim_tf(kind, pts):
    kt = ";".join(f"{t / DUR:.4f}" for t, _ in pts)
    vals = ";".join(str(v) for _, v in pts)
    return f'<animateTransform attributeName="transform" type="{kind}" values="{vals}" keyTimes="{kt}" dur="{DUR}s" repeatCount="indefinite"/>'


def window(t0, t1, fade=.12):
    return [(0, 0), (t0, 0), (t0 + .04, 1), (t1, 1), (min(t1 + fade, DUR), 0), (DUR, 0)]


def flash(t0, t1, x, y, content, grow=1.6):
    w = window(t0, t1)
    sc = [(0, .2), (t0, .2), (t0 + .04, grow), (t1, 1), (min(t1 + .12, DUR), 1.15), (DUR, 1.15)]
    return (f'<g transform="translate({x:g},{y:g})"><g opacity="0">{anim("opacity", w)}'
            f'{anim_tf("scale", sc)}{content}</g></g>')


def burst(color, r=26, spikes=10):
    pts = [f"{math.cos(math.pi * i / spikes) * (r if i % 2 == 0 else r * .45):.1f},"
           f"{math.sin(math.pi * i / spikes) * (r if i % 2 == 0 else r * .45):.1f}" for i in range(spikes * 2)]
    return f'<polygon points="{" ".join(pts)}" fill="{color}" opacity=".9"/>'


def word(text, color, size=22):
    return (f'<text text-anchor="middle" y="{size * .35:.0f}" font-size="{size}" font-weight="900" fill="{color}" '
            f'stroke="#0d1117" stroke-width="4" paint-order="stroke" font-style="italic">{text}</text>')


def hit(t, x, y, text, color, size=18, r=22, hold=.16, ink="#fff3d6"):
    return flash(t, t + hold, x, y, burst(color, r) + word(text, ink, size), 1.5)


def hexagon(r):
    return " ".join(f"{r * .62 * math.cos(math.radians(60 * i)):.1f},{r * math.sin(math.radians(60 * i)):.1f}" for i in range(6))


def ripple(t, x, y):
    """The barrier lighting up where a hit lands."""
    shape = (f'<polygon points="{hexagon(70)}" fill="#58a6ff" fill-opacity=".12" stroke="#9ecbff" stroke-width="3"/>'
             f'<polygon points="{hexagon(48)}" fill="none" stroke="#58a6ff" stroke-opacity=".6" stroke-width="2"/>')
    return flash(t, t + .12, x, y, shape, 1.15)


def orb(t0, t1, p0, p1, color, r):
    pts = [(0, f"{p0[0]},{p0[1]}"), (t0, f"{p0[0]},{p0[1]}"), (t1, f"{p1[0]},{p1[1]}"), (DUR, f"{p1[0]},{p1[1]}")]
    return (f'<g opacity="0">{anim("opacity", window(t0, t1, .05))}<g>{anim_tf("translate", pts)}'
            f'<circle r="{r * 2.4}" fill="{color}" opacity=".25"/><circle r="{r}" fill="{color}"/>'
            f'<circle r="{r * .45}" fill="#fff" opacity=".85"/></g></g>')


def steps(drops, end=9.9):
    pts, cur = [(0, 1)], 1
    for t, v in drops:
        pts += [(t - .01, cur), (t, v)]
        cur = v
    return pts + [(end, cur), (DUR, 1)]


def hp_bar(x, y, mirror, pts, color):
    tf = f'translate({x + 250},{y}) scale(-1,1)' if mirror else f'translate({x},{y})'
    return (f'<g transform="{tf}"><rect width="250" height="10" rx="5" fill="#21262d"/>'
            f'<rect height="10" rx="5" fill="{color}" width="250">{anim("width", [(t, f"{250 * v:g}") for t, v in pts])}</rect></g>')


def shake(times):
    pts = [(0, "0,0")]
    for t in times:
        pts += [(t, "0,0"), (t + .03, "7,-4"), (t + .06, "-6,3"), (t + .09, "3,-2"), (t + .13, "0,0")]
    return anim_tf("translate", pts + [(DUR, "0,0")])


def gear():
    """The beast's halo: a gear that clanks round each time it adapts."""
    teeth = "".join(f'<rect x="-3.5" y="-21" width="7" height="7" rx="1" transform="rotate({i * 45})"/>' for i in range(8))
    turns = [(0, 0), (2.42, 0), (2.52, 45), (4.60, 45), (4.70, 90), (6.40, 90), (6.80, 200), (7.0, 215),
             (10.0, 215), (10.05, 0), (DUR, 0)]
    return (f'<g transform="translate(0,-100)"><g class="gear">{anim_tf("rotate", turns)}'
            f'<circle r="16" fill="none" stroke-width="3.5"/>{teeth}<circle r="5"/>'
            f'<line x1="-16" x2="16" stroke-width="2"/><line y1="-16" y2="16" stroke-width="2"/></g></g>')


def render():
    hb, hs = BEAST_HIP, SORC_HIP
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">
<defs>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="3" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="bigglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <radialGradient id="purple"><stop offset="0" stop-color="#fff" /><stop offset=".35" stop-color="#e2d1ff"/>
    <stop offset=".7" stop-color="#a371f7" stop-opacity=".8"/><stop offset="1" stop-color="#a371f7" stop-opacity="0"/></radialGradient>
  <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a371f7" stop-opacity="0"/>
    <stop offset=".3" stop-color="#c9a7ff"/><stop offset=".5" stop-color="#ffffff"/><stop offset=".7" stop-color="#c9a7ff"/>
    <stop offset="1" stop-color="#a371f7" stop-opacity="0"/></linearGradient>
  <radialGradient id="spot" cy=".9" r=".7"><stop offset="0" stop-color="#a371f7" stop-opacity=".16"/><stop offset="1" stop-color="#a371f7" stop-opacity="0"/></radialGradient>
  <linearGradient id="newhp" x1="0" x2="1"><stop offset="0" stop-color="#39d353"/><stop offset="1" stop-color="#a371f7"/></linearGradient>
</defs>
<style>
  .beast line, .beast circle {{ stroke: #9aa4af; stroke-width: 7; stroke-linecap: round; fill: #9aa4af; }}
  .beast .head {{ fill: #0d1117; }}
  .beast .eye {{ fill: #ff4d4d; stroke: none; }}
  .beast .gear rect, .beast .gear circle, .beast .gear line {{ stroke: #e3b341; fill: #e3b341; }}
  .beast .gear circle:first-of-type {{ fill: none; }}
  .beast .gear {{ filter: url(#glow); }}
  .beast .gear * {{ stroke-width: 2.2; }}
  .beast .gear circle:first-of-type {{ stroke-width: 3.5; }}
  .sorc line, .sorc circle {{ stroke: #d2b8ff; stroke-width: 5; stroke-linecap: round; fill: #d2b8ff; }}
  .sorc .head {{ fill: #1a1030; }}
  .sorc {{ filter: url(#glow); }}
  .ghost line, .ghost circle {{ stroke: #a371f7; stroke-width: 5; stroke-linecap: round; fill: #a371f7; }}
  .ghost .head {{ fill: none; }}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="2"/>
<ellipse cx="{W / 2}" cy="{GROUND}" rx="{W / 2}" ry="140" fill="url(#spot)"/>
<text x="40" y="38" fill="#8b949e" font-size="17" font-weight="700" letter-spacing="2">OLD ME</text>
<text x="40" y="56" fill="#ff7b72" font-size="11">bug form · adapts to every fix</text>
<text x="{W - 40}" y="38" fill="#d2b8ff" font-size="17" font-weight="700" letter-spacing="2" text-anchor="end" filter="url(#glow)">NEW ME</text>
<text x="{W - 40}" y="56" fill="#a371f7" font-size="11" text-anchor="end">v2.0 · C++ · Python · FastAPI · Data</text>
<text x="{W / 2}" y="46" fill="#e6edf3" font-size="26" font-weight="900" text-anchor="middle" font-style="italic" letter-spacing="2">VS</text>
''']
    parts.append(hp_bar(40, 66, False, steps([(1.74, .86), (4.24, .74), (4.50, .64), (6.8, 0)]), "#8b949e"))
    parts.append(hp_bar(W - 290, 66, True, steps([(3.0, .5)]), "url(#newhp)"))

    # screen flash for the purple beam (behind everything)
    parts.append(f'<rect width="{W}" height="{H}" rx="14" fill="#a371f7" opacity="0">'
                 f'{anim("opacity", [(0, 0), (6.55, 0), (6.6, .35), (6.9, .12), (7.2, 0), (DUR, 0)])}</rect>')

    parts.append(f'<g>{shake([1.74, 3.0, 6.6])}')
    parts.append(f'<line x1="40" y1="{GROUND}" x2="{W - 40}" y2="{GROUND}" stroke="#30363d" stroke-width="2"/>')
    for i in range(1, 12):
        x = 40 + i * (W - 80) / 12
        parts.append(f'<line x1="{x:.0f}" y1="{GROUND}" x2="{x + (x - W / 2) * .2:.0f}" y2="{H - 12}" stroke="#161b22" stroke-width="1.5"/>')

    # barrier ripples where the beast's hits are stopped
    for t in (.85, 1.0, 1.15):
        parts.append(ripple(t, 555, hs - 40))
    parts.append(flash(.85, 1.3, 555, hs - 130, word("BARRIER", "#9ecbff", 14), 1.2))
    # barrier shatters once the beast has adapted
    shards = "".join(f'<line x1="{math.cos(a) * 20:.0f}" y1="{math.sin(a) * 30:.0f}" x2="{math.cos(a) * 46:.0f}" '
                     f'y2="{math.sin(a) * 70:.0f}" stroke="#9ecbff" stroke-width="3" stroke-linecap="round"/>'
                     for a in [i * .7 for i in range(9)])
    parts.append(flash(2.88, 3.05, 560, hs - 40, f'<polygon points="{hexagon(70)}" fill="none" stroke="#58a6ff" stroke-dasharray="14 10" stroke-width="3"/>{shards}', 1.8))

    # blue pull, red push
    parts.append(orb(1.30, 1.48, (540, hs - 60), (470, hb - 60), "#3c96ff", 14))
    parts.append(orb(1.62, 1.72, (530, hs - 60), (490, hb - 60), "#ff3c46", 14))

    # charging: blue and red orbit together, then fuse into purple
    cx, cy = 650, hs - 40 - 88
    parts.append(f'<g transform="translate({cx},{cy})"><g opacity="0">'
                 f'{anim("opacity", [(0, 0), (5.1, 0), (5.3, 1), (6.25, 1), (6.35, 0), (DUR, 0)])}'
                 f'<g>{anim_tf("rotate", [(0, 0), (5.1, 0), (6.3, 900), (DUR, 900)])}'
                 f'<circle r="11" fill="#3c96ff" filter="url(#glow)">{anim("cx", [(0, -46), (5.1, -46), (6.3, 0), (DUR, 0)])}</circle>'
                 f'<circle r="11" fill="#ff3c46" filter="url(#glow)">{anim("cx", [(0, 46), (5.1, 46), (6.3, 0), (DUR, 0)])}</circle>'
                 f'</g></g>'
                 f'<circle r="0" fill="url(#purple)" filter="url(#bigglow)">'
                 f'{anim("r", [(0, 0), (6.2, 0), (6.5, 34), (6.6, 44), (7.0, 30), (7.15, 0), (DUR, 0)])}</circle></g>')
    # the purple beam
    parts.append(f'<g opacity="0">{anim("opacity", [(0, 0), (6.55, 0), (6.6, 1), (6.95, 1), (7.15, 0), (DUR, 0)])}'
                 f'<rect x="0" y="{cy - 34}" width="{cx}" height="68" fill="url(#beam)" filter="url(#bigglow)">'
                 f'{anim("height", [(0, 10), (6.55, 10), (6.62, 68), (6.95, 60), (7.15, 6), (DUR, 6)])}'
                 f'{anim("y", [(0, cy - 5), (6.55, cy - 5), (6.62, cy - 34), (6.95, cy - 30), (7.15, cy - 3), (DUR, cy - 3)])}</rect></g>')

    eyes = '<circle class="eye" cx="4" cy="-66" r="2.6"/><circle class="eye" cx="10" cy="-66" r="2.2"/>'
    beast_fade = anim("opacity", [(0, 1), (9.85, 1), (10.05, 0), (10.35, 0), (10.6, 1), (DUR, 1)])
    parts.append(f'<g class="beast">{beast_fade}{figure(0, False, BEAST_S, hb, eyes + gear())}</g>')
    for lag, op in ((.1, .14), (.05, .26)):
        parts.append(f'<g class="ghost" opacity="0">{anim("opacity", [(0, 0), (3.9, 0), (4.0, op), (7.3, op), (7.5, 0), (DUR, 0)])}'
                     f'{figure(1, True, SORC_S, hs, begin=lag)}</g>')
    parts.append(f'<g class="sorc">{figure(1, True, SORC_S, hs)}</g>')

    parts += [
        flash(.05, .5, W / 2, 150, word("FINAL BOSS: OLD ME", "#ff7b72", 26), 1.4),
        hit(1.50, 480, hb - 70, "PULL", "#3c96ff", 16, 24, ink="#d6ebff"),
        hit(1.74, 470, hb - 70, "PUSH!", "#ff3c46", 22, 30, .2),
        flash(2.45, 2.85, 245, 108, word("⚙ ADAPTED", "#e3b341", 18), 1.5),
        hit(3.00, 600, hs - 60, "SHATTER!", "#58a6ff", 18, 34, .2, "#d6ebff"),
        hit(4.24, 520, hs - 70, "KICK", "#a371f7"),
        hit(4.50, 510, hs - 50, "BAM!", "#a371f7"),
        flash(4.66, 5.0, 455, 110, word("⚙ ADAPTED", "#e3b341", 18), 1.5),
        flash(5.15, 6.25, W / 2 + 40, 130, word("BLUE + RED …", "#d2b8ff", 20), 1.2),
        flash(6.55, 7.1, W / 2 - 40, 130, word("PURPLE!", "#f0e6ff", 40), 1.8),
        flash(6.85, 7.4, 260, 150, word("TOO SLOW TO ADAPT", "#e3b341", 16), 1.3),
        flash(7.2, 9.5, 270, 200, word("K.O.", "#f85149", 50), 1.5),
        flash(8.0, 9.5, 630, 120, word("LEVEL UP ▲", "#39d353", 16), 1.3),
    ]
    parts.append('</g>')
    parts.append(f'<text x="{W / 2}" y="{H - 10}" fill="#484f58" font-size="11" text-anchor="middle">every bug adapts. every commit makes me stronger.</text>')
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dist/fight.svg"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(render())
    print("Wrote", out, f"({os.path.getsize(out) / 1024:.0f} KB)")
