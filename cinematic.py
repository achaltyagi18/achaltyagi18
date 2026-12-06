#!/usr/bin/env python3
"""Contribution City, cinematic cut.

Renders your GitHub contribution graph as a 3D city and films it:
  1. the camera flies low down a street while buildings rise around it
  2. it cranes up and swings round the city
  3. it settles on the overview shot and your name + total fade in
More contributions on a day = taller building. Output: an animated GIF.

Usage:
  GITHUB_TOKEN=... python cinematic.py <username> [out.gif]
  python cinematic.py --demo [out.gif]       # fake data, for previewing
Needs: pip install pillow
"""
import json, math, os, random, sys, urllib.request
from PIL import Image, ImageDraw, ImageFont

# ---- settings --------------------------------------------------------------
W, H = 720, 360          # output size
SS = 2                   # supersampling for smooth edges
FPS = 20
FLIGHT, CRANE, OUTRO = 3.4, 3.2, 1.0   # seconds per shot
HOLD_MS = 5000           # how long the final shot stays before looping
MAX_H = 7.0              # height (in cells) of your busiest day
SIZE = 0.62              # building footprint (leaves streets between rows)
FOV = 1.15               # focal length factor

BG_TOP, FOG = (4, 6, 10), (14, 22, 24)
GROUND, EMPTY = (11, 15, 20), (22, 27, 34)
LEVELS = [(22, 27, 34), (14, 68, 41), (0, 109, 50), (38, 166, 65), (57, 211, 83)]
TEXT, SUB = (230, 237, 243), (139, 148, 158)
LEVEL_IDX = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2,
             "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}

QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{totalContributions weeks{contributionDays{
contributionCount weekday contributionLevel}}}}}}"""


# ---- data ------------------------------------------------------------------
def fetch(username, token):
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": username}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "contribution-city"})
    with urllib.request.urlopen(req) as r:
        data = json.load(r)
    if "errors" in data:
        sys.exit(f"GitHub API error: {data['errors']}")
    cal = data["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    days = [(w, d["weekday"], d["contributionCount"], LEVEL_IDX[d["contributionLevel"]])
            for w, week in enumerate(cal["weeks"]) for d in week["contributionDays"]]
    return cal["totalContributions"], days


def demo_data():
    random.seed(7)
    days = []
    for i in range(371):
        w, d = divmod(i, 7)
        busy = 0.5 + 0.5 * math.sin(w / 6)
        c = 0 if random.random() > 0.35 + 0.5 * busy else int(random.expovariate(1 / (2 + 9 * busy)))
        days.append([w, d, c])
    mx = max(c for *_, c in days)
    days = [(w, d, c, 0 if c == 0 else min(4, 1 + int(4 * c / (mx + 1)))) for w, d, c in days]
    return sum(c for _, _, c, _ in days), days


# ---- tiny 3D engine --------------------------------------------------------
def sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def cross(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def norm(a):
    l = math.sqrt(dot(a, a)) or 1
    return (a[0] / l, a[1] / l, a[2] / l)
def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def smooth(t):
    t = max(0.0, min(1.0, t))
    return t * t * (3 - 2 * t)
def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3
def mix(c1, c2, t): return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))
def scale(c, f): return tuple(max(0, min(255, int(x * f))) for x in c)


class Camera:
    def __init__(self, pos, target, zoom=FOV):
        self.pos, self.zoom = pos, zoom
        self.f = norm(sub(target, pos))
        self.r = norm(cross(self.f, (0, 1, 0)))
        self.u = cross(self.r, self.f)

    def to_cam(self, p):
        d = sub(p, self.pos)
        return (dot(d, self.r), dot(d, self.u), dot(d, self.f))

    def project_poly(self, pts, near=0.05):
        cam = [self.to_cam(p) for p in pts]
        # clip against the near plane (Sutherland-Hodgman, one plane)
        out = []
        for i, a in enumerate(cam):
            b = cam[(i + 1) % len(cam)]
            if a[2] >= near:
                out.append(a)
            if (a[2] >= near) != (b[2] >= near):
                t = (near - a[2]) / (b[2] - a[2])
                out.append(lerp(a, b, t))
        if len(out) < 3:
            return None, 0
        fx = self.zoom * W * SS / 2
        scr = [(W * SS / 2 + fx * x / z, H * SS / 2 - fx * y / z) for x, y, z in out]
        return scr, sum(z for *_, z in out) / len(out)


LIGHT = norm((-0.5, 0.9, 0.6))


def box_faces(x0, z0, x1, z1, h):
    """Yields (corners, outward normal) for the 5 visible-able faces of a box."""
    a, b, c, d = (x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)
    A, B, C, D = (x0, h, z0), (x1, h, z0), (x1, h, z1), (x0, h, z1)
    return [([A, B, C, D], (0, 1, 0)), ([d, c, C, D], (0, 0, 1)), ([a, A, B, b], (0, 0, -1)),
            ([a, d, D, A], (-1, 0, 0)), ([b, B, C, c], (1, 0, 0))]


# ---- the film --------------------------------------------------------------
def bezier(p0, p1, p2, t):
    return tuple((1 - t) ** 2 * a + 2 * (1 - t) * t * b + t * t * c for a, b, c in zip(p0, p1, p2))


FIRST = 0   # first week that has contributions (set in render)


def camera_at(t, weeks):
    street = 4.0                                   # the street between rows 3 and 4
    start_x = max(-5.0, FIRST - 6.0)               # fly where the buildings are
    end_x = min(start_x + weeks * 0.45 + 5, weeks - 10.0)
    span = weeks - max(0, FIRST - 2)                # frame just the part with buildings
    mid = weeks - span / 2
    overview_pos, overview_tgt = (mid - weeks * 0.38, 40.0, 64.0), (mid - span * 0.4 * (1 - span / weeks), -1.5 + 4.5 * (1 - span / weeks), 3.5)
    end_zoom = 2.55 * min(1.35, (weeks / (span + 6)) ** 0.5)
    if t < FLIGHT:
        k = smooth(t / FLIGHT) * 0.85 + (t / FLIGHT) * 0.15
        x = start_x + (end_x - start_x) * k
        sway = 0.08 * math.sin(t * 2.1)
        return Camera((x, 0.45 + 0.15 * k, street + sway), (x + 6, 0.9 + 0.5 * k, street - 0.3))
    k = smooth((t - FLIGHT) / CRANE)
    start_pos = (end_x, 0.6, street)
    start_tgt = (end_x + 6, 1.4, street - 0.3)
    ctrl = (end_x + 22, 16.0, 34.0)               # swing out to the front-right, then left
    pos = bezier(start_pos, ctrl, overview_pos, k)
    tgt = lerp(start_tgt, overview_tgt, k)
    return Camera(pos, tgt, FOV + (end_zoom - FOV) * smooth((t - FLIGHT - CRANE * 0.3) / (CRANE * 0.7)))


def rise(t, w, weeks):
    """0..1 progress of week w's buildings: a wave that runs just ahead of the camera."""
    start = 0.1 + max(0, w - FIRST) * ((FLIGHT + CRANE * 0.6) / max(1, weeks - FIRST))
    return ease_out((t - start) / 0.9)


def load_font(size, bold=False):
    names = (["DejaVuSans-Bold.ttf", "Arial Bold.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"]
             if bold else ["DejaVuSans.ttf", "Arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"])
    for n in names:
        try:
            return ImageFont.truetype(n, size)
        except OSError:
            pass
    return ImageFont.load_default(size=size)


def frame(t, days, max_c, weeks, username, total, fonts):
    cam = camera_at(t, weeks)
    img = Image.new("RGB", (W * SS, H * SS))
    dr = ImageDraw.Draw(img)
    for y in range(0, H * SS, 4):                  # sky gradient
        dr.rectangle([0, y, W * SS, y + 4], fill=mix(BG_TOP, FOG, (y / (H * SS)) ** 1.6))

    def fogged(color, depth):
        return mix(color, FOG, min(1.0, (depth / 170.0) ** 1.5))

    def poly(pts, color):
        scr, depth = cam.project_poly(pts)
        if scr:
            dr.polygon(scr, fill=fogged(color, depth))

    poly([(-400, 0, -400), (450, 0, -400), (450, 0, 400), (-400, 0, 400)], GROUND)

    half = SIZE / 2
    buildings = []
    for w, d, c, lvl in days:
        x, z = w + 0.5, d + 0.5
        p = rise(t, w, weeks) if c else 0
        h = (0.25 + (MAX_H - 0.25) * (c / max_c) ** 0.8) * p if c else 0
        if h < 0.03:
            poly([(x - half, 0.01, z - half), (x + half, 0.01, z - half),
                  (x + half, 0.01, z + half), (x - half, 0.01, z + half)],
                 LEVELS[lvl] if p > 0 else EMPTY)
        else:
            dist = dot(sub((x, h / 2, z), cam.pos), sub((x, h / 2, z), cam.pos))
            buildings.append((dist, x, z, h, LEVELS[lvl]))

    for _, x, z, h, color in sorted(buildings, reverse=True):   # far to near
        for pts, n in box_faces(x - half, z - half, x + half, z + half, h):
            centre = tuple(sum(v) / 4 for v in zip(*pts))
            if dot(n, sub(cam.pos, centre)) <= 0:
                continue                                         # facing away
            light = 0.75 + 0.65 * max(0.0, dot(n, LIGHT))
            poly(pts, scale(color, light))

    img = img.resize((W, H), Image.LANCZOS)
    dr = ImageDraw.Draw(img, "RGBA")

    # cinematic letterbox bars that slide away when the camera settles
    bar = int(H * 0.11 * (1 - smooth((t - FLIGHT - CRANE * 0.55) / (CRANE * 0.45))))
    if bar > 0:
        dr.rectangle([0, 0, W, bar], fill=(0, 0, 0))
        dr.rectangle([0, H - bar, W, H], fill=(0, 0, 0))

    a = smooth((t - FLIGHT - CRANE + 0.2) / 0.8)
    if a > 0:
        dy = int(8 * (1 - a))
        dr.text((24, 20 + dy), f"{username}'s contribution city", font=fonts[0], fill=TEXT + (int(255 * a),))
        dr.text((24, 50 + dy), f"{total:,} contributions in the last year", font=fonts[1], fill=SUB + (int(255 * a),))
    return img


def render(username, total, days, out):
    global FIRST
    weeks = max(w for w, *_ in days) + 1
    FIRST = min((w for w, _, c, _ in days if c), default=0)
    max_c = max(c for *_, c, _ in days) or 1
    fonts = (load_font(22, bold=True), load_font(14))
    duration = FLIGHT + CRANE + OUTRO
    n = int(duration * FPS)
    frames = [frame(i / FPS, days, max_c, weeks, username, total, fonts) for i in range(n + 1)]
    # one shared palette keeps the GIF small and stops colours flickering
    palette = frames[-1].quantize(colors=128, method=Image.MEDIANCUT)
    gif = [f.quantize(palette=palette, dither=Image.Dither.NONE) for f in frames]
    durations = [1000 // FPS] * len(gif)
    durations[-1] = HOLD_MS
    gif[0].save(out, save_all=True, append_images=gif[1:], duration=durations, loop=0, optimize=True)
    print(f"Wrote {out}: {len(gif)} frames, {os.path.getsize(out) / 1e6:.1f} MB, {total} contributions")


def main():
    args = sys.argv[1:]
    if not args:
        sys.exit(__doc__)
    if args[0] == "--demo":
        username, (total, days) = "demo", demo_data()
    else:
        token = os.environ.get("GITHUB_TOKEN") or sys.exit("Set GITHUB_TOKEN")
        username = args[0]
        total, days = fetch(username, token)
    out = args[1] if len(args) > 1 else "dist/city.gif"
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    render(username, total, days, out)


if __name__ == "__main__":
    main()
