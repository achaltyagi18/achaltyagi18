#!/usr/bin/env python3
"""Contribution City, cinematic cut.

Renders your GitHub contribution graph as a 3D city and films it:
  0. intro: a hooded sorcerer fuses a blue and a red orb into a purple
     blast that fires at the camera and flashes into the city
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
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

# ---- settings --------------------------------------------------------------
W, H = 720, 360          # output size
SS = 2                   # supersampling for smooth edges
FPS = 20
INTRO, FLIGHT, CRANE, OUTRO = 4.2, 3.4, 3.2, 1.0   # seconds per shot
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


# ---- intro: the purple blast -----------------------------------------------
BLUE, RED, PURPLE = (60, 150, 255), (255, 60, 70), (170, 70, 255)


def glow(size, blobs, blur):
    """blobs: (x, y, r, colour). Returns a blurred additive light layer."""
    layer = Image.new("RGB", size)
    d = ImageDraw.Draw(layer)
    for x, y, r, c in blobs:
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    return layer.filter(ImageFilter.GaussianBlur(blur))


def sorcerer(d, cx, base, s, fill, detailed=False):
    """An original masked sorcerer: long tall-collar coat, messy dark hair,
    and a armoured half-mask over the lower face. fill=one colour gives the
    silhouette (used for the rim light); detailed=True paints each part."""
    P = lambda pts: [(cx + x * s, base + y * s) for x, y in pts]
    c = (lambda k: fill) if not detailed else (lambda k: {
        "coat": (20, 17, 34), "trim": (52, 36, 92), "collar": (28, 22, 46), "skin": (58, 48, 66),
        "hair": (30, 18, 48), "hair_hi": (58, 44, 110), "mask": (34, 34, 52), "seam": (150, 90, 255)}[k])
    d.polygon(P([(-68, 0), (-54, -78), (-40, -112), (40, -112), (54, -78), (68, 0)]), fill=c("coat"))   # long coat
    d.polygon(P([(-36, -104), (-76, -86), (-90, -70), (-82, -63), (-60, -77), (-32, -88)]), fill=c("coat"))  # sleeves
    d.polygon(P([(36, -104), (76, -86), (90, -70), (82, -63), (60, -77), (32, -88)]), fill=c("coat"))
    d.line(P([(0, -110), (0, 0)]), fill=c("trim"), width=max(1, int(2 * s)))                          # coat seam
    d.polygon(P([(-30, -110), (-34, -146), (-20, -138), (0, -130), (20, -138), (34, -146), (30, -110)]), fill=c("collar"))  # tall collar
    d.ellipse(P([(-16, -172), (16, -132)]), fill=c("skin"))                                             # head
    d.polygon(P([(-16, -152), (16, -152), (15, -142), (8, -134), (0, -131), (-8, -134), (-15, -142)]), fill=c("mask"))  # half-mask
    if detailed:
        d.line(P([(-16, -151), (16, -151)]), fill=c("seam"), width=max(1, int(1.5 * s)))
        for vx in (-7, 0, 7):                                                                            # mask vents
            d.line(P([(vx, -146), (vx, -138)]), fill=(70, 60, 100), width=max(1, int(s)))
    hair = [(-18, -150), (-22, -160), (-27, -166), (-19, -170), (-24, -181), (-12, -178), (-8, -190),
            (0, -180), (8, -189), (12, -177), (24, -182), (19, -170), (27, -165), (21, -159), (18, -150),
            (14, -160), (8, -156), (4, -163), (-2, -157), (-8, -164), (-12, -157)]                      # messy fringe
    d.polygon(P(hair), fill=c("hair"))
    if detailed:
        d.line(P([(-19, -170), (-12, -178), (-8, -190)]), fill=c("hair_hi"), width=max(1, int(1.2 * s)))
        d.line(P([(8, -189), (12, -177), (24, -182)]), fill=c("hair_hi"), width=max(1, int(1.2 * s)))


def intro_frame(t, first_city):
    w, h = W, H
    cx, base, s = w / 2, h + 14, 1.55
    lh, rh = (cx - 86 * s, base - 70 * s), (cx + 86 * s, base - 70 * s)    # hands
    rnd = random.Random(int(t * FPS))
    img = Image.new("RGB", (w, h), (3, 3, 8))
    d = ImageDraw.Draw(img)
    for i in range(70):                                   # dust in the dark
        r2 = random.Random(i)
        x, y = r2.uniform(0, w), (r2.uniform(0, h) - t * r2.uniform(4, 14)) % h
        d.point((x, y), fill=(40, 40, 70))

    k_in = smooth(t / 0.6)
    grow = smooth((t - 0.6) / 1.0)                         # orbs appear
    merge = smooth((t - 1.6) / 0.8)                        # orbs spiral together
    fuse = smooth((t - 2.4) / 0.5)                         # purple sphere forms
    fire = smooth((t - 2.9) / 0.6)                         # blast flies at camera
    fade = smooth((t - 3.5) / 0.7)                         # flash fades into the city

    shake = (rnd.uniform(-1, 1) * 5 * fuse * (1 - fire), rnd.uniform(-1, 1) * 5 * fuse * (1 - fire))
    img = ImageChops.add(img, glow((w, h), [(cx, base - 95 * s, 150 * s * (1 + 0.06 * math.sin(t * 6)) * k_in, scale((70, 25, 130), k_in))], 40)); d = ImageDraw.Draw(img)
    rim = Image.new("L", (w, h)); sorcerer(ImageDraw.Draw(rim), cx + shake[0], base + shake[1], s * 1.02, 255)
    rim_col = mix(PURPLE, mix(mix(BLUE, RED, 0.5), PURPLE, fuse), grow)
    img.paste(Image.new("RGB", (w, h), scale(rim_col, 0.95 * max(grow, k_in * 0.75))), mask=rim.filter(ImageFilter.GaussianBlur(4)))
    sorcerer(d, cx + shake[0], base + shake[1], s, None, detailed=True)
    ey = base - 156 * s + shake[1]                         # glowing eyes above the mask
    eye = int(255 * k_in)
    for ex in (-9, 9):
        d.ellipse([cx + ex * s - 5, ey - 3, cx + ex * s + 5, ey + 3], fill=(eye * 3 // 4, eye * 7 // 8, eye))

    pulse = 1 + 0.06 * math.sin(t * 6)
    blobs = [(cx - 9 * s, ey, 9 * k_in, (120, 200, 255)), (cx + 9 * s, ey, 9 * k_in, (120, 200, 255))]
    sparks = []
    centre = (cx, base - 118 * s)
    if grow > 0 and fuse < 1:
        ang = merge * math.pi * 2.5
        rad = (1 - merge) * 86 * s
        bp = (centre[0] - math.cos(ang) * rad, centre[1] - math.sin(ang) * rad * 0.35 + (1 - merge) * 58 * s)
        rp = (centre[0] + math.cos(ang) * rad, centre[1] + math.sin(ang) * rad * 0.35 + (1 - merge) * 58 * s)
        r = (6 + 12 * grow) * (1 - fuse)
        blobs += [(bp[0], bp[1], r * 2.4, scale(BLUE, 0.5)), (rp[0], rp[1], r * 2.4, scale(RED, 0.5)),
                  (bp[0], bp[1], r, BLUE), (rp[0], rp[1], r, RED)]
        for i in range(26):                               # blue pulls in, red pushes out
            a = random.Random(i).uniform(0, 6.28)
            ph = (t * 1.3 + i / 26) % 1
            db = 46 * (1 - ph) * grow
            sparks.append((bp[0] + math.cos(a) * db, bp[1] + math.sin(a) * db, BLUE))
            dr_ = 10 + 46 * ph * grow
            sparks.append((rp[0] + math.cos(a + 1) * dr_, rp[1] + math.sin(a + 1) * dr_, RED))
    if fuse > 0:
        r = 6 + 40 * fuse + fire * (w * 1.1)
        cyc = 1 + 0.08 * math.sin(t * 40)
        blobs += [(centre[0], centre[1], r * 2.2 * cyc, scale(PURPLE, 0.55)),
                  (centre[0], centre[1], r * cyc, PURPLE),
                  (centre[0], centre[1], r * 0.45, (235, 210, 255))]
        for i in range(int(14 * fuse * (1 - fire))):     # crackle
            a = rnd.uniform(0, 6.28); l = rnd.uniform(30, 90)
            x0, y0 = centre
            pts = [(x0, y0)]
            for j in range(4):
                pts.append((x0 + math.cos(a) * l * (j + 1) / 4 + rnd.uniform(-8, 8),
                            y0 + math.sin(a) * l * (j + 1) / 4 + rnd.uniform(-8, 8)))
            d.line(pts, fill=(210, 170, 255), width=1)
    light = glow((w, h), blobs, 6)
    sp = ImageDraw.Draw(light)
    for x, y, c in sparks:
        sp.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=c)
    img = ImageChops.add(img, light)
    img = ImageChops.add(img, glow((w, h), blobs, 22))

    if fire > 0:                                          # blast floods the screen
        flash = Image.new("RGB", (w, h), mix(PURPLE, (255, 245, 255), math.sin(math.pi * min(1.0, fire * 0.95)) * 0.9))
        img = Image.blend(img, flash, min(1.0, fire ** 2))
    if fade > 0:
        img = Image.blend(img, first_city, fade ** 0.6)

    dr = ImageDraw.Draw(img)
    bar = int(H * 0.11)
    dr.rectangle([0, 0, W, bar], fill=(0, 0, 0))
    dr.rectangle([0, H - bar, W, H], fill=(0, 0, 0))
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
    frames = [intro_frame(i / FPS, frames[0]) for i in range(int(INTRO * FPS))] + frames
    # one shared palette keeps the GIF small and stops colours flickering
    samples = frames[::6] + [frames[-1]]
    sheet = Image.new("RGB", (W // 2, H // 2 * len(samples)))
    for i, f in enumerate(samples):
        sheet.paste(f.resize((W // 2, H // 2)), (0, i * H // 2))
    palette = sheet.quantize(colors=255, method=Image.MEDIANCUT)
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
