#!/usr/bin/env python3
"""OLD ME (giant adapting bug-beast) vs NEW ME (sorcerer): an original city
battle that loops forever. They smash each other through buildings, which crack
and come crashing down. The beast's gear halo clanks each time it adapts; new
me finishes with blue + red fused into a purple beam that levels the block.
At the end the city rebuilds itself and the fight starts again.
Pure SVG + SMIL so it plays inside a GitHub README.

Usage: python fight.py [dist/fight.svg]
"""
import math, os, random, sys

W, H, GROUND = 860, 380, 345
DUR = 16.0
SNAP = ".15 .7 .3 1"
BEAST_S, SORC_S = 1.12, 0.9
BEAST_HIP = GROUND - 52 * BEAST_S
SORC_HIP = GROUND - 52 * SORC_S
REBUILD = (14.8, 15.6)          # the city rises back up before the loop restarts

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
    "kickWind":   P(30, 90, -20, 60, 78, -95, -5, -5, -12),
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

# (seconds, beast pose, x, y, sorcerer pose, x, y, sorcerer spin)
TL = [
    (0.00, "guard", 300, 0, "float", 560, -8, 0),
    (0.45, "roar", 300, 0, "float", 560, -12, 0),
    (0.75, "guard", 420, 0, "float", 560, -8, 0),
    (0.90, "jab", 478, 0, "float", 562, -8, 0),            # stopped by the barrier
    (1.05, "cross", 482, 0, "float", 562, -10, 0),
    (1.20, "kick", 486, 0, "float", 562, -8, 0),
    (1.35, "guard", 470, 0, "cast", 556, -8, 0),           # blue: pull
    (1.52, "pulled", 505, 0, "float", 560, -8, 0),
    (1.64, "pulled", 512, 0, "castB", 552, -8, 0),         # red: push
    (1.74, "launched", 390, -40, "float", 556, -8, 0),
    (1.95, "launched", 170, -30, "float", 560, -10, 0),
    (2.05, "launched", 95, -10, "float", 560, -8, 0),      # CRASH into building A
    (2.30, "lying", 95, 55, "float", 560, -10, 0),
    (2.90, "crouch", 100, 12, "float", 560, -8, 0),
    (3.20, "roar", 110, 0, "float", 560, -10, 0),          # gear clanks: ADAPTED
    (3.50, "guard", 300, 0, "float", 560, -8, 0),
    (3.70, "guard", 460, 0, "float", 560, -8, 0),
    (3.82, "smash", 500, 0, "block", 562, -4, 0),          # smashes the barrier
    (3.95, "smash", 505, 0, "launched", 640, -30, 0),
    (4.15, "guard", 500, 0, "launched", 745, -20, 0),
    (4.25, "guard", 500, 0, "launched", 785, -5, 0),       # CRASH into building B
    (4.50, "guard", 505, 0, "lying", 790, 46, 0),
    (5.20, "guard", 520, 0, "crouch", 780, 12, 0),
    (5.50, "guard", 540, 0, "guard", 760, 0, 0),
    (5.70, "guard", 560, 0, "jumpKick", 680, -30, 0),
    (5.85, "recoil", 545, 0, "jumpKick", 620, -15, 0),     # flying kick
    (6.00, "guard", 550, 0, "jab", 610, 0, 0),
    (6.12, "recoil", 540, 0, "cross", 605, 0, 0),
    (6.25, "block", 545, 0, "roundhouse", 610, 0, 0),      # gear clanks again: blocks
    (6.42, "kickWind", 555, 0, "recoil", 640, 0, 0),
    (6.55, "kick", 565, 0, "launched", 690, -24, 0),
    (6.75, "guard", 560, 0, "launched", 712, -6, 0),       # CRASH into building C
    (6.90, "guard", 555, 0, "lying", 712, 46, 0),
    (7.40, "guard", 550, 0, "crouch", 712, 12, 0),
    (7.70, "guard", 540, 0, "guard", 690, 0, 0),
    (7.85, "guard", 535, 0, "tuck", 640, -60, -180),
    (8.05, "guard", 530, 0, "jumpKick", 590, -30, -360),
    (8.07, "guard", 530, 0, "jumpKick", 588, -30, 0),
    (8.20, "recoil", 520, 0, "jumpKick", 565, -18, 0),     # flying kick
    (8.35, "launched", 400, -40, "guard", 545, 0, 0),
    (8.60, "launched", 230, -25, "guard", 545, 0, 0),
    (8.75, "launched", 165, -8, "guard", 548, 0, 0),       # CRASH into building D
    (9.00, "lying", 165, 55, "guard", 550, 0, 0),
    (9.60, "crouch", 170, 12, "float", 555, -15, 0),
    (9.90, "roar", 180, 0, "charge", 560, -30, 0),
    (11.0, "roar", 180, 0, "charge", 560, -32, 0),         # blue + red -> purple
    (11.3, "roar", 180, 0, "cast", 556, -30, 0),           # purple beam
    (11.45, "launched", 160, -40, "cast", 558, -30, 0),
    (11.8, "lying", 160, 55, "float", 550, -20, 0),
    (12.4, "lying", 160, 55, "guard", 520, 0, 0),
    (12.9, "lying", 160, 55, "victory", 520, -5, 0),
    (14.4, "lying", 160, 55, "victory", 520, 0, 0),
    (14.7, "lying", 160, 55, "float", 540, -8, 0),
    (15.4, "guard", 300, 0, "float", 556, -8, 0),
    (16.0, "guard", 300, 0, "float", 560, -8, 0),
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
    up_cls = ' class="sleeve"' if fist else ' class="thigh"'
    return (f'<g>{rot([-a for a in up], begin)}<line y2="{l1}"{up_cls}/>'
            f'<g transform="translate(0,{l1})"><g>{rot([-a for a in low], begin)}<line y2="{l2}"/>{end}</g></g></g>')


def robe(idx):
    """Sorcerer outfits drawn in torso space (neck y=-50, hips y=0), so they follow every pose."""
    if idx == 0:   # OLD ME: tattered crimson hooded robe
        hem = ["M-7,-50 L7,-50 L11,-6 L15,22 L9,16 L4,26 L-3,18 L-9,28 L-14,19 L-20,27 L-12,-6 Z",
               "M-7,-50 L7,-50 L11,-6 L13,24 L8,17 L2,27 L-5,19 L-12,29 L-17,20 L-24,25 L-12,-6 Z"]
        return (f'<path class="robe" d="{hem[0]}"><animate attributeName="d" values="{hem[0]};{hem[1]};{hem[0]}" dur=".7s" repeatCount="indefinite"/></path>'
                '<path class="sash" d="M-11,-8 L11,-8 L11,-2 L-11,-2 Z"/>'
                '<path class="hood" d="M-15,-58 Q-17,-84 0,-86 Q15,-82 15,-60 L11,-50 L-13,-50 Z"/>'
                '<path class="hoodtip" d="M-12,-80 Q-24,-82 -30,-72 Q-22,-74 -14,-70 Z"/>')
    # NEW ME: long dark coat, high collar, glowing trim, headband with flowing tails
    hem = ["M-6,-50 L6,-50 L9,-8 L12,24 L-4,22 L-14,30 L-22,24 L-10,-8 Z",
           "M-6,-50 L6,-50 L9,-8 L13,23 L-4,23 L-17,28 L-27,19 L-10,-8 Z"]
    tails = ["M-11,-70 Q-22,-72 -30,-64 M-11,-68 Q-20,-62 -27,-56", "M-11,-70 Q-23,-76 -32,-72 M-11,-68 Q-22,-66 -30,-62"]
    return (f'<path class="robe" d="{hem[0]}"><animate attributeName="d" values="{hem[0]};{hem[1]};{hem[0]}" dur=".55s" repeatCount="indefinite"/></path>'
            '<path class="trim" d="M0,-48 L1,-6"/>'
            '<path class="sash" d="M-10,-9 L10,-9 L10,-4 L-10,-4 Z"/>'
            '<path class="collar" d="M-8,-47 L-12,-62 L-3,-52 Z M7,-47 L10,-60 L3,-52 Z"/>'
            f'<path class="band" d="{tails[0]}"><animate attributeName="d" values="{tails[0]};{tails[1]};{tails[0]}" dur=".45s" repeatCount="indefinite"/></path>')


BAND = '<line class="bandline" x1="-12" x2="12" y1="-69" y2="-69"/>'


def figure(idx, mirror, scale, hip, extra="", begin=0):
    o = 0 if idx == 0 else 3
    poses = [POSES[k[1 + o]] for k in TL]
    j = lambda n: [p[n] for p in poses]
    move = ";".join(f"{k[2 + o]:g},{hip + k[3 + o]:g}" for k in TL)
    spin = [k[7] if idx else 0 for k in TL]
    body = (f'{limb(j("hipB"), j("knB"), 26, 26, begin)}{limb(j("hipF"), j("knF"), 26, 26, begin)}'
            f'<g>{rot(j("lean"), begin)}<line y2="-50"/>{robe(idx)}<circle cy="-64" r="12" class="head"/>'
            f'{BAND if idx else ""}{extra}'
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


def steps(drops, end=14.6):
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
    turns = [(0, 0), (3.18, 0), (3.28, 45), (6.23, 45), (6.33, 90), (9.6, 90), (10.9, 400), (11.4, 430),
             (14.9, 430), (14.95, 0), (DUR, 0)]
    return (f'<g transform="translate(0,-100)"><g class="gear">{anim_tf("rotate", turns)}'
            f'<circle r="16" fill="none" stroke-width="3.5"/>{teeth}<circle r="5"/>'
            f'<line x1="-16" x2="16" stroke-width="2"/><line y1="-16" y2="16" stroke-width="2"/></g></g>')


def windows(x, w, h, rng, lit_color, dim_color, lit_chance):
    out = []
    for r in range(int((h - 16) / 13)):
        for c in range(int((w - 8) / 11)):
            lit = rng.random() < lit_chance
            out.append(f'<rect x="{x + 6 + c * 11}" y="{GROUND - h + 10 + r * 13}" width="5" height="7" '
                       f'fill="{lit_color if lit else dim_color}" opacity="{.85 if lit else .5}"/>')
    return "".join(out)


def building(x, w, h, crash, seed):
    """A building that cracks and comes down at `crash` seconds, then rebuilds."""
    rng = random.Random(seed)
    body = (f'<rect x="{x}" y="{GROUND - h}" width="{w}" height="{h}" fill="#0d2418" stroke="#238636" stroke-width="1.5"/>'
            f'<rect x="{x - 3}" y="{GROUND - h - 4}" width="{w + 6}" height="5" fill="#1a7f37"/>'
            f'<line x1="{x + w * .7}" y1="{GROUND - h - 4}" x2="{x + w * .7}" y2="{GROUND - h - 20}" stroke="#238636" stroke-width="2"/>'
            f'<circle cx="{x + w * .7}" cy="{GROUND - h - 21}" r="2.5" fill="#f85149"/>'
            + windows(x, w, h, rng, "#39d353", "#0f3d22", .45))
    cx = x + w / 2
    cracks = (f'<path d="M{cx - 6},{GROUND - h * .75} l10,14 l-8,12 l12,16 l-6,14 M{cx + 4},{GROUND - h * .45} l-12,10 l6,12" '
              f'fill="none" stroke="#e6edf3" stroke-width="2"/>')
    cr_op = anim("opacity", [(0, 0), (crash, 0), (crash + .03, 1), (crash + .45, 1), (crash + .6, 0), (DUR, 0)])
    fall = anim_tf("translate", [(0, "0,0"), (crash + .12, "0,0"), (crash + .2, "4,6"), (crash + .3, "-4,18"),
                                 (crash + .75, f"0,{h + 10}"), (REBUILD[0], f"0,{h + 10}"), (REBUILD[1], "0,0"), (DUR, "0,0")])
    tilt = anim_tf("rotate", [(0, f"0 {cx} {GROUND}"), (crash + .15, f"0 {cx} {GROUND}"), (crash + .75, f"{rng.choice([-9, 9])} {cx} {GROUND}"),
                              (REBUILD[0], f"{rng.choice([-9, 9])} {cx} {GROUND}"), (REBUILD[1], f"0 {cx} {GROUND}"), (DUR, f"0 {cx} {GROUND}")])
    return f'<g>{fall}<g>{tilt}{body}<g opacity="0">{cr_op}{cracks}</g></g></g>'


def dust(t, x, w):
    """A dust cloud and flying debris where a building comes down."""
    rng = random.Random(int(x))
    chunks = "".join(f'<rect x="{rng.uniform(-w, w):.0f}" y="{rng.uniform(-60, -10):.0f}" width="{rng.randint(4, 9)}" '
                     f'height="{rng.randint(4, 9)}" fill="#238636" transform="rotate({rng.randint(0, 90)})"/>' for _ in range(10))
    cloud = "".join(f'<ellipse cx="{dx}" cy="{dy}" rx="{rx}" ry="{rx * .6:.0f}" fill="#6e7681" opacity=".35"/>'
                    for dx, dy, rx in ((-w * .5, -6, w * .45), (0, -14, w * .6), (w * .5, -4, w * .45), (0, -30, w * .4)))
    return flash(t + .1, t + .9, x, GROUND, cloud + chunks, 1.5)


def skyline():
    """Far-away buildings behind the fight (they never fall)."""
    rng = random.Random(3)
    out, x = [], 20
    while x < W - 20:
        w, h = rng.randint(34, 60), rng.randint(90, 230)
        out.append(f'<rect x="{x}" y="{GROUND - h}" width="{w}" height="{h}" fill="#0b1310"/>')
        out.append(windows(x, w, h, rng, "#1f6f3a", "#0d1a14", .18))
        x += w + rng.randint(2, 10)
    return "".join(out)


# the buildings that get smashed: (x, width, height, crash time)
SMASHABLE = [(40, 70, 170, 2.05), (130, 60, 120, 8.75), (330, 58, 150, 11.32), (680, 55, 112, 6.75), (760, 72, 182, 4.25)]


def render():
    hb, hs = BEAST_HIP, SORC_HIP
    parts = [f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" font-family="ui-monospace,SFMono-Regular,Menlo,Consolas,monospace">
<defs>
  <filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="2.5" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <filter id="bigglow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="8" result="b"/>
    <feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
  <radialGradient id="purple"><stop offset="0" stop-color="#fff" /><stop offset=".35" stop-color="#e2d1ff"/>
    <stop offset=".7" stop-color="#a371f7" stop-opacity=".8"/><stop offset="1" stop-color="#a371f7" stop-opacity="0"/></radialGradient>
  <linearGradient id="beam" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#a371f7" stop-opacity="0"/>
    <stop offset=".3" stop-color="#c9a7ff"/><stop offset=".5" stop-color="#ffffff"/><stop offset=".7" stop-color="#c9a7ff"/>
    <stop offset="1" stop-color="#a371f7" stop-opacity="0"/></linearGradient>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0d1117"/><stop offset="1" stop-color="#101c1a"/></linearGradient>
  <linearGradient id="newhp" x1="0" x2="1"><stop offset="0" stop-color="#39d353"/><stop offset="1" stop-color="#a371f7"/></linearGradient>
  <pattern id="rain" width="46" height="70" patternUnits="userSpaceOnUse">
    <line x1="10" y1="0" x2="4" y2="16" stroke="#9ecbff" stroke-opacity=".35" stroke-width="1.2"/>
    <line x1="34" y1="30" x2="28" y2="46" stroke="#9ecbff" stroke-opacity=".25" stroke-width="1"/>
    <line x1="22" y1="52" x2="18" y2="62" stroke="#c9a7ff" stroke-opacity=".25" stroke-width="1"/>
    <animateTransform attributeName="patternTransform" type="translate" values="0,0;-12,70" dur=".55s" repeatCount="indefinite"/>
  </pattern>
  <radialGradient id="moonglow"><stop offset="0" stop-color="#e6edf3" stop-opacity=".35"/><stop offset="1" stop-color="#e6edf3" stop-opacity="0"/></radialGradient>
  <clipPath id="aboveground"><rect width="{W}" height="{GROUND}"/></clipPath>
  <clipPath id="card"><rect x="2" y="2" width="{W - 4}" height="{H - 4}" rx="13"/></clipPath>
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
  .sorc line, .sorc circle {{ stroke: #d2b8ff; stroke-width: 5.5; stroke-linecap: round; fill: #d2b8ff; }}
  .sorc .head {{ fill: #1a1030; }}
  .sorc {{ filter: url(#glow); }}
  .beast .robe {{ fill: #3a0d12; stroke: #8b1e2b; stroke-width: 2; stroke-linejoin: round; }}
  .beast .hood, .beast .hoodtip {{ fill: #2a080c; stroke: #8b1e2b; stroke-width: 2; }}
  .beast .sash {{ fill: #e3b341; }}
  .beast .sleeve {{ stroke: #5a1219; stroke-width: 10; }}
  .beast .thigh {{ stroke: #2a080c; }}
  .sorc .robe {{ fill: #140c2a; stroke: #a371f7; stroke-width: 1.6; stroke-linejoin: round; }}
  .sorc .trim {{ stroke: #c9a7ff; stroke-width: 1.4; fill: none; }}
  .sorc .collar {{ fill: #140c2a; stroke: #a371f7; stroke-width: 1.4; }}
  .sorc .sash {{ fill: #39d353; }}
  .sorc .sleeve {{ stroke: #241645; stroke-width: 8; }}
  .sorc .band {{ fill: none; stroke: #39d353; stroke-width: 2.2; stroke-linecap: round; }}
  .sorc line.bandline {{ stroke: #39d353; stroke-width: 3; }}
  .ghost line, .ghost circle {{ stroke: #a371f7; stroke-width: 5.5; stroke-linecap: round; fill: #a371f7; }}
  .ghost .head {{ fill: none; }}
</style>
<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="url(#sky)" stroke="#30363d" stroke-width="2"/>
<g clip-path="url(#card)">
''']
    # screen flash for the purple beam
    parts.append(f'<rect width="{W}" height="{H}" fill="#a371f7" opacity="0">'
                 f'{anim("opacity", [(0, 0), (11.25, 0), (11.3, .35), (11.6, .12), (11.9, 0), (DUR, 0)])}</rect>')
    parts.append(f'<g>{shake([1.74, 2.05, 3.95, 4.25, 6.75, 8.75, 11.3])}')
    parts.append('<circle cx="640" cy="128" r="70" fill="url(#moonglow)"/><circle cx="640" cy="128" r="24" fill="#e6edf3" opacity=".9"/>'
                 '<circle cx="632" cy="122" r="5" fill="#c9d1d9"/><circle cx="648" cy="136" r="3.5" fill="#c9d1d9"/><circle cx="645" cy="118" r="2.5" fill="#c9d1d9"/>')
    # lightning bolts in the sky at the start and when the purple beam fires
    for t, x in ((.25, 250), (11.27, 600)):
        bolt = f'<polyline points="{x},86 {x - 12},130 {x + 4},128 {x - 14},180 {x + 10},140 {x - 4},142 {x + 8},86" fill="#f0e6ff" opacity=".9" filter="url(#glow)"/>'
        parts.append(f'<g opacity="0">{anim("opacity", [(0, 0), (t, 0), (t + .03, 1), (t + .09, .2), (t + .13, 1), (t + .25, 0), (DUR, 0)])}{bolt}</g>')
    parts.append(skyline())
    parts.append(f'<g clip-path="url(#aboveground)">' + "".join(building(x, w, h, t, i) for i, (x, w, h, t) in enumerate(SMASHABLE)) + '</g>')
    parts.append(f'<rect y="{GROUND}" width="{W}" height="{H - GROUND}" fill="#0a0f0c"/>'
                 f'<line x1="0" y1="{GROUND}" x2="{W}" y2="{GROUND}" stroke="#238636" stroke-opacity=".6" stroke-width="2"/>')
    for i in range(1, 16):
        x = i * W / 16
        parts.append(f'<line x1="{x:.0f}" y1="{GROUND}" x2="{x + (x - W / 2) * .15:.0f}" y2="{H}" stroke="#14251b" stroke-width="1.5"/>')

    # barrier ripples where the beast's hits are stopped
    for t in (.90, 1.05, 1.20):
        parts.append(ripple(t, 520, hs - 38))
    parts.append(flash(.9, 1.35, 520, hs - 112, word("BARRIER", "#9ecbff", 13), 1.2))
    shards = "".join(f'<line x1="{math.cos(a) * 16:.0f}" y1="{math.sin(a) * 24:.0f}" x2="{math.cos(a) * 40:.0f}" '
                     f'y2="{math.sin(a) * 60:.0f}" stroke="#9ecbff" stroke-width="3" stroke-linecap="round"/>'
                     for a in [i * .7 for i in range(9)])
    parts.append(flash(3.82, 4.0, 525, hs - 38, f'<polygon points="{hexagon(58)}" fill="none" stroke="#58a6ff" stroke-dasharray="12 9" stroke-width="3"/>{shards}', 1.8))

    parts.append(orb(1.35, 1.52, (520, hs - 45), (520, hb - 40), "#3c96ff", 11))
    parts.append(orb(1.64, 1.74, (515, hs - 45), (525, hb - 40), "#ff3c46", 11))

    # charge: blue and red orbit together, then fuse into purple
    cx, cy = 505, hs - 30 - 70
    parts.append(f'<g transform="translate({cx},{cy})"><g opacity="0">'
                 f'{anim("opacity", [(0, 0), (9.9, 0), (10.1, 1), (11.0, 1), (11.1, 0), (DUR, 0)])}'
                 f'<g>{anim_tf("rotate", [(0, 0), (9.9, 0), (11.05, 900), (DUR, 900)])}'
                 f'<circle r="9" fill="#3c96ff" filter="url(#glow)">{anim("cx", [(0, -40), (9.9, -40), (11.05, 0), (DUR, 0)])}</circle>'
                 f'<circle r="9" fill="#ff3c46" filter="url(#glow)">{anim("cx", [(0, 40), (9.9, 40), (11.05, 0), (DUR, 0)])}</circle>'
                 f'</g></g>'
                 f'<circle r="0" fill="url(#purple)" filter="url(#bigglow)">'
                 f'{anim("r", [(0, 0), (10.95, 0), (11.25, 30), (11.35, 40), (11.7, 26), (11.85, 0), (DUR, 0)])}</circle></g>')
    parts.append(f'<g opacity="0">{anim("opacity", [(0, 0), (11.25, 0), (11.3, 1), (11.65, 1), (11.85, 0), (DUR, 0)])}'
                 f'<rect x="0" y="{cy - 30}" width="{cx}" height="60" fill="url(#beam)" filter="url(#bigglow)">'
                 f'{anim("height", [(0, 8), (11.25, 8), (11.32, 60), (11.65, 52), (11.85, 6), (DUR, 6)])}'
                 f'{anim("y", [(0, cy - 4), (11.25, cy - 4), (11.32, cy - 30), (11.65, cy - 26), (11.85, cy - 3), (DUR, cy - 3)])}</rect></g>')

    eyes = '<circle class="eye" cx="4" cy="-66" r="2.6"/><circle class="eye" cx="10" cy="-66" r="2.2"/>'
    beast_fade = anim("opacity", [(0, 1), (14.6, 1), (14.8, 0), (15.3, 0), (15.7, 1), (DUR, 1)])
    parts.append(f'<g class="beast">{beast_fade}{figure(0, False, BEAST_S, hb, eyes + gear())}</g>')
    for lag, op in ((.1, .14), (.05, .26)):
        parts.append(f'<g class="ghost" opacity="0">{anim("opacity", [(0, 0), (7.6, 0), (7.7, op), (12.3, op), (12.5, 0), (DUR, 0)])}'
                     f'{figure(1, True, SORC_S, hs, begin=lag)}</g>')
    parts.append(f'<g class="sorc">{figure(1, True, SORC_S, hs)}</g>')

    for x, w, h, t in SMASHABLE:
        parts.append(dust(t, x + w / 2, w))
    parts += [
        flash(.05, .5, W / 2, 150, word("FINAL BOSS: OLD ME", "#ff7b72", 26), 1.4),
        hit(1.52, 505, hb - 50, "PULL", "#3c96ff", 15, 22, ink="#d6ebff"),
        hit(1.74, 495, hb - 50, "PUSH!", "#ff3c46", 20, 28, .2),
        hit(2.05, 90, GROUND - 120, "CRASH!", "#f0b429", 22, 34, .3),
        flash(3.2, 3.6, 120, 165, word("⚙ ADAPTED", "#e3b341", 17), 1.5),
        hit(3.95, 560, hs - 50, "SHATTER!", "#58a6ff", 17, 30, .2, "#d6ebff"),
        hit(4.25, 790, GROUND - 130, "CRASH!", "#f0b429", 22, 34, .3),
        hit(5.85, 585, hs - 60, "KICK", "#a371f7"),
        hit(6.12, 575, hs - 40, "BAM!", "#a371f7"),
        flash(6.25, 6.6, 545, 180, word("⚙ ADAPTED", "#e3b341", 17), 1.5),
        hit(6.75, 710, GROUND - 100, "CRASH!", "#f0b429", 22, 34, .3),
        flash(7.4, 7.9, 712, 200, word("STILL STANDING", "#d2b8ff", 14), 1.3),
        hit(8.2, 545, hs - 50, "FLYING KICK!", "#a371f7", 15, 28, .2),
        hit(8.75, 165, GROUND - 90, "CRASH!", "#f0b429", 22, 34, .3),
        flash(9.6, 10.9, 190, 170, word("⚙ ADAPTING…", "#e3b341", 15), 1.2),
        flash(10.0, 11.0, W / 2 + 60, 130, word("BLUE + RED …", "#d2b8ff", 20), 1.2),
        flash(11.3, 11.85, W / 2, 130, word("PURPLE!", "#f0e6ff", 40), 1.8),
        flash(11.5, 12.1, 230, 160, word("TOO SLOW TO ADAPT", "#e3b341", 16), 1.3),
        flash(11.9, 14.4, 270, 210, word("K.O.", "#f85149", 50), 1.5),
        flash(12.9, 14.4, 520, 170, word("LEVEL UP ▲", "#39d353", 16), 1.3),
        flash(14.9, 15.7, W / 2, 140, word("REBUILDING…", "#39d353", 18), 1.2),
    ]
    parts.append(f'<rect width="{W}" height="{H}" fill="url(#rain)"/>')
    parts.append(f'<rect width="{W}" height="{H}" fill="#e6edf3" opacity="0">'
                 f'{anim("opacity", [(0, 0), (.25, 0), (.28, .35), (.34, .05), (.38, .3), (.5, 0), (DUR, 0)])}</rect>')
    parts.append('</g></g>')
    parts.append(f'''<rect x="0" y="0" width="{W}" height="86" fill="#0d1117" opacity=".72"/>
<text x="40" y="38" fill="#8b949e" font-size="17" font-weight="700" letter-spacing="2">OLD ME</text>
<text x="40" y="56" fill="#ff7b72" font-size="11">bug form · adapts to every fix</text>
<text x="{W - 40}" y="38" fill="#d2b8ff" font-size="17" font-weight="700" letter-spacing="2" text-anchor="end" filter="url(#glow)">NEW ME</text>
<text x="{W - 40}" y="56" fill="#a371f7" font-size="11" text-anchor="end">v2.0 · C++ · Python · FastAPI · Data</text>
<text x="{W / 2}" y="46" fill="#e6edf3" font-size="26" font-weight="900" text-anchor="middle" font-style="italic" letter-spacing="2">VS</text>''')
    parts.append(hp_bar(40, 66, False, steps([(1.74, .86), (2.05, .74), (5.85, .66), (6.12, .58), (8.2, .48), (8.75, .32), (11.3, 0)]), "#8b949e"))
    parts.append(hp_bar(W - 290, 66, True, steps([(3.95, .62), (4.25, .5), (6.55, .4), (6.75, .28)]), "url(#newhp)"))
    parts.append(f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="none" stroke="#30363d" stroke-width="2"/>')
    parts.append(f'<text x="{W / 2}" y="{H - 10}" fill="#484f58" font-size="11" text-anchor="middle">every bug adapts. every commit makes me stronger.</text>')
    parts.append("</svg>")
    return "\n".join(parts)


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "dist/fight.svg"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    with open(out, "w") as f:
        f.write(render())
    print("Wrote", out, f"({os.path.getsize(out) / 1024:.0f} KB)")
