"""Deterministic pixel-art generator for the FROSTLINE 2.0 Phase 00.1 visual prototype.

Every sprite is drawn pixel by pixel from the palette below. Nothing is scaled,
smoothed or anti-aliased. Outputs:
  assets/prototype/*.png            native-resolution source PNGs (RGBA where needed)
  scenes/prototype/frostline_prototype.tscn   the prototype scene (generated)
  docs/prototype/previews/*.png     4x nearest-neighbour previews
  docs/prototype/sprite_contact_sheet.png

Run from the project root with the Sprite Gen venv interpreter:
  tools/sprite-gen/.venv/Scripts/python.exe tools/pixel_art/generate_prototype.py
"""

import math
import random
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ART = ROOT / "assets" / "prototype"
PREVIEW = ROOT / "docs" / "prototype" / "previews"
SHEET = ROOT / "docs" / "prototype" / "sprite_contact_sheet.png"
SCENE = ROOT / "scenes" / "prototype" / "frostline_prototype.tscn"

WORLD_W, WORLD_H = 400, 300
PREVIEW_SCALE = 4


def hexc(h: str) -> tuple:
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5)) + (255,)


PAL = {
    # snow and ice
    "snow0": hexc("#eef6fa"), "snow1": hexc("#d3e4ee"), "snow2": hexc("#b0c8da"), "snow3": hexc("#8ca7bf"),
    "ice": hexc("#9fd0ee"), "ice_d": hexc("#5f8fb8"),
    # packed path
    "path0": hexc("#c2d2de"), "path1": hexc("#a0b4c6"),
    # stone
    "stone0": hexc("#aeb7c9"), "stone1": hexc("#737c93"), "stone2": hexc("#4a5067"), "flag": hexc("#bcc6d4"),
    # conifers
    "pine0": hexc("#3f7b72"), "pine1": hexc("#27514f"), "pine2": hexc("#173236"),
    "trunk": hexc("#5c4842"), "trunk_d": hexc("#3a2c2a"),
    # winter vegetation
    "grass0": hexc("#94a68f"), "grass1": hexc("#617364"), "straw": hexc("#b29a70"),
    # explorer
    "coat0": hexc("#4a72a0"), "coat1": hexc("#2d4c71"), "coat2": hexc("#1f3452"),
    "skin": hexc("#eabb99"), "skin_d": hexc("#c4917a"),
    "scarf": hexc("#c4503e"), "hat": hexc("#d8a84a"), "hat_d": hexc("#9e7329"),
    "hair": hexc("#6e4230"), "boot": hexc("#2b2634"),
    "pack": hexc("#8a6442"), "pack_l": hexc("#ad8259"),
    "eye": hexc("#1c1f2c"),
    # outline and lighting
    "outline": hexc("#161b29"),
    "shadow": hexc("#8ca7bf"),
    "vignette": hexc("#14203a"),
}


# ---------------------------------------------------------------- helpers

def canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def add_outline(img: Image.Image) -> Image.Image:
    """Recolour every opaque pixel that touches transparency to the outline colour.

    The outline stays inside the sprite bounds, so canvas sizes never change.
    """
    w, h = img.size
    src = img.load()
    out = img.copy()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if not (0 <= nx < w and 0 <= ny < h) or src[nx, ny][3] == 0:
                    dst[x, y] = PAL["outline"]
                    break
    return out


def fill_rect(px, w, h, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if 0 <= x < w and 0 <= y < h:
                px[x, y] = color


# ---------------------------------------------------------------- conifers

def conifer(w: int, h: int, tiers: int, max_width: float, snow: float, seed: int) -> Image.Image:
    rng = random.Random(seed)
    img = canvas(w, h)
    px = img.load()
    cx = w // 2 - 1
    trunk_h = 5
    canopy_h = h - trunk_h - 1
    tier_h = int(canopy_h * 0.6)
    fill_rect(px, w, h, cx, h - trunk_h, cx, h - 1, PAL["trunk"])
    fill_rect(px, w, h, cx + 1, h - trunk_h, cx + 1, h - 1, PAL["trunk_d"])
    # Top tier first so each lower tier's snow line stays visible over the tier above it.
    for t in range(tiers):
        top = int((canopy_h - tier_h) * t / (tiers - 1)) if tiers > 1 else 0
        bottom = top + tier_h
        half_max = max_width / 2 * (0.55 + 0.45 * (t + 1) / tiers)
        for y in range(top, min(bottom, h - trunk_h - 1) + 1):
            k = (y - top) / tier_h
            half = int(round(half_max * (0.18 + 0.82 * k)))
            for x in range(cx - half, cx + half + 1):
                if not 0 <= x < w:
                    continue
                if x < cx - half * 0.3:
                    c = PAL["pine0"]
                elif x > cx + half * 0.45:
                    c = PAL["pine2"]
                else:
                    c = PAL["pine1"]
                # Snow sits on the upper branches: wide at the tier top, with a drip rim below.
                if y == top and abs(x - cx) <= half_max * snow:
                    c = PAL["snow0"]
                elif y == top + 1 and abs(x - cx) <= half_max * snow * 0.85:
                    c = PAL["snow1"] if (x + t) % 3 else PAL["snow0"]
                elif y == bottom:
                    c = PAL["snow2"] if (x - cx) % 3 == 0 else PAL["pine2"]
                px[x, y] = c
    # Needle texture on the canopy (never on snow pixels).
    for y in range(h - trunk_h - 1):
        for x in range(w):
            c = px[x, y]
            if c in (PAL["pine0"], PAL["pine1"]) and rng.random() < 0.12:
                px[x, y] = PAL["pine2"] if x >= cx else PAL["pine0"]
    return add_outline(img)


# ---------------------------------------------------------------- rocks

def rock(w: int, h: int, seed: int, cap_depth: float) -> Image.Image:
    rng = random.Random(seed)
    img = canvas(w, h)
    px = img.load()
    cx = (w - 1) / 2
    cy = (h - 1) / 2 + 0.5
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / (w / 2)
            dy = (y - cy) / (h / 2)
            if dx * dx + dy * dy > 1.0:
                continue
            light = -(dx + dy) * 0.5
            if light > 0.2:
                c = PAL["stone0"]
            elif light > -0.35:
                c = PAL["stone1"]
            else:
                c = PAL["stone2"]
            if dy < -cap_depth:
                c = PAL["snow0"] if rng.random() < 0.85 else PAL["snow1"]
            elif dy < -cap_depth + 0.15 and rng.random() < 0.35:
                c = PAL["snow1"]
            px[x, y] = c
    return add_outline(img)


# ---------------------------------------------------------------- winter vegetation

def tuft(w: int, h: int, seed: int) -> Image.Image:
    rng = random.Random(seed)
    img = canvas(w, h)
    px = img.load()
    # Two-pixel blades with staggered heights. Flat decor: no outline, so the blades read as grass.
    for x0 in range(1, w - 2, 3):
        blade = rng.randint(3, h - 1)
        for dx in (0, 1):
            x = x0 + dx
            for y in range(h - blade + dx, h):
                px[x, y] = PAL["grass1"] if y > h - blade + 1 else PAL["grass0"]
        px[x0, h - blade] = PAL["straw"]
        if rng.random() < 0.5:
            px[x0 + 1, h - blade] = PAL["snow0"]
    return img


def frozen_shrub(w: int, h: int, seed: int) -> Image.Image:
    rng = random.Random(seed)
    img = canvas(w, h)
    px = img.load()
    cx = (w - 1) / 2
    cy = h - 1 - (h / 2 - 0.5)  # dome centre sits on the ground line
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / (w / 2)
            dy = (y - cy) / (h / 2)
            if dx * dx + dy * dy <= 1.0:
                c = PAL["grass0"] if x < cx else PAL["grass1"]
                if dy < -0.35:
                    c = PAL["snow0"] if rng.random() < 0.8 else PAL["snow1"]
                px[x, y] = c
    return add_outline(img)


# ---------------------------------------------------------------- ancient arch

def arch_ruin() -> Image.Image:
    rng = random.Random(7)
    W, H = 72, 64
    img = canvas(W, H)
    px = img.load()

    def stone_at(x, y, xl, xr):
        course = y // 5
        if y % 5 == 0 or (x + (course % 2) * 4) % 8 == 0:
            return PAL["stone2"]
        if x <= xl + 1:
            return PAL["stone0"]
        if x >= xr - 1:
            return PAL["stone2"]
        return PAL["stone1"]

    left_jag = [0, 2, 1, 0, 3, 1, 0, 2, 4, 1, 0, 2]
    right_jag = [0, 1, 3, 0, 2, 4, 1, 0, 2, 0, 1, 3]
    # Left pillar: x 8..19, tall and jagged.
    for i, x in enumerate(range(8, 20)):
        top = 16 + left_jag[i]
        for y in range(top, 64):
            px[x, y] = stone_at(x, y, 8, 19)
        px[x, top] = PAL["snow0"]
        if rng.random() < 0.5:
            px[x, top + 1] = PAL["snow1"]
    # Right pillar: x 52..63, broken lower.
    for i, x in enumerate(range(52, 64)):
        top = 27 + right_jag[i]
        for y in range(top, 64):
            px[x, y] = stone_at(x, y, 52, 63)
        px[x, top] = PAL["snow0"]
        if rng.random() < 0.5:
            px[x, top + 1] = PAL["snow1"]
    # Arch band: springs from the pillars, broken before the right pillar.
    for x in range(20, 52):
        if x >= 43:
            break
        # Semicircular arch: springs at y=34, apex at y=19.
        arc_top = 34 - 15 * math.sqrt(max(0.0, 1 - ((x - 35.5) / 16.5) ** 2))
        y0 = int(arc_top)
        for y in range(y0, y0 + 5):
            px[x, y] = stone_at(x, y, 20, 51)
        if 33 <= x <= 38:
            for y in range(y0, y0 + 5):
                px[x, y] = PAL["stone0"]
        px[x, y0] = PAL["snow0"] if rng.random() < 0.85 else PAL["snow1"]
    # Faint ice rune on the left pillar (the only magic accent).
    for x, y in ((13, 37), (12, 38), (14, 38), (13, 39)):
        px[x, y] = PAL["ice"]
    # Fallen rubble at the base.
    for x0, y0, x1 in ((22, 57, 28), (44, 59, 49), (30, 61, 33)):
        fill_rect(px, W, H, x0, y0, x1, 63, PAL["stone1"])
        fill_rect(px, W, H, x0, 63, x1, 63, PAL["stone2"])
        px[x0, y0] = PAL["snow0"]
        for x in range(x0, x1 + 1):
            px[x, y0] = PAL["snow0"] if rng.random() < 0.7 else PAL["snow1"]
    return add_outline(img)


# ---------------------------------------------------------------- explorer

def explorer_frame(step: int, row: str) -> Image.Image:
    """Draw one 16x24 frame. step 0 = idle, 1 and 2 = walk poses. row in down/right/up."""
    img = canvas(16, 24)
    px = img.load()

    def fr(x0, y0, x1, y1, key):
        fill_rect(px, 16, 24, x0, y0, x1, y1, PAL[key])

    if row == "right":
        # Backpack sits on the far side of the body.
        fr(3, 10, 4, 15, "pack")
        px[3, 10] = PAL["pack_l"]
        legs = [(5, 6, 0), (8, 9, 0)] if step == 0 else [(4, 5, 1), (9, 10, 0)] if step == 1 else [(6, 7, 0), (7, 8, 1)]
        for x0, x1, lift in legs:
            fr(x0, 18, x1, 21, "coat2")
            fr(x0, 22 - lift, x1, 23 - lift, "boot")
        fr(5, 10, 10, 17, "coat0")
        fr(5, 10, 5, 17, "coat1")
        fr(5, 15, 10, 15, "coat2")
        ax0, ax1 = {0: (8, 9), 1: (9, 10), 2: (7, 8)}[step]
        fr(ax0, 11, ax1, 15, "coat1")
        fr(ax0, 16, ax1, 16, "skin")
        fr(5, 9, 10, 9, "scarf")
        fr(5, 4, 10, 8, "skin")
        fr(5, 4, 6, 7, "hair")
        px[9, 6] = PAL["eye"]
        px[9, 8] = PAL["skin_d"]
        fr(4, 1, 10, 2, "hat")
        fr(3, 3, 11, 3, "hat_d")
    else:
        if row == "down":
            legs = [(5, 6, 0), (9, 10, 0)] if step == 0 else [(4, 5, 1), (9, 10, 0)] if step == 1 else [(5, 6, 0), (10, 11, 1)]
        else:
            legs = [(5, 6, 0), (9, 10, 0)] if step == 0 else [(4, 5, 1), (9, 10, 0)] if step == 1 else [(5, 6, 0), (10, 11, 1)]
        for x0, x1, lift in legs:
            fr(x0, 18, x1, 21, "coat2")
            fr(x0, 22 - lift, x1, 23 - lift, "boot")
        fr(4, 10, 11, 17, "coat0")
        fr(4, 15, 11, 15, "coat2")
        if row == "down":
            fr(7, 11, 8, 16, "coat1")
            left_y = 12 if step == 1 else 11
            right_y = 12 if step == 2 else 11
            fr(3, left_y, 3, left_y + 4, "coat1")
            fr(12, right_y, 12, right_y + 4, "coat1")
            fr(4, 9, 11, 9, "scarf")
            fr(5, 4, 10, 8, "skin")
            fr(5, 4, 5, 6, "hair")
            fr(10, 4, 10, 6, "hair")
            px[6, 6] = PAL["eye"]
            px[9, 6] = PAL["eye"]
            px[6, 8] = PAL["skin_d"]
            px[9, 8] = PAL["skin_d"]
            fr(4, 1, 11, 2, "hat")
            fr(3, 3, 12, 3, "hat_d")
        else:
            # Back view: pack fills the torso, no face.
            fr(5, 10, 10, 15, "pack")
            fr(5, 10, 10, 10, "pack_l")
            fr(4, 9, 11, 9, "scarf")
            fr(5, 4, 10, 8, "hair")
            fr(4, 1, 11, 2, "hat")
            fr(3, 3, 12, 3, "hat_d")
            left_y = 12 if step == 1 else 11
            right_y = 12 if step == 2 else 11
            fr(3, left_y, 3, left_y + 4, "coat1")
            fr(12, right_y, 12, right_y + 4, "coat1")
    return add_outline(img)


def explorer_sheet() -> Image.Image:
    """3 columns (idle, walk A, walk B) x 4 rows (down, left, right, up)."""
    sheet = canvas(48, 96)
    rows = ["down", "left", "right", "up"]
    for r, name in enumerate(rows):
        for c in range(3):
            if name == "left":
                frame = explorer_frame(c, "right").transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            else:
                frame = explorer_frame(c, name)
            sheet.paste(frame, (c * 16, r * 24))
    return sheet


# ---------------------------------------------------------------- effects

def snowflake() -> Image.Image:
    img = canvas(2, 2)
    for x in range(2):
        for y in range(2):
            img.putpixel((x, y), PAL["snow0"])
    return img


def vignette(w: int, h: int) -> Image.Image:
    """Subtle cool edge darkening. Alpha steps are quantised so it reads as pixel shading."""
    img = Image.new("RGBA", (w, h), PAL["vignette"][:3] + (0,))
    px = img.load()
    for y in range(h):
        for x in range(w):
            nx = (x - (w - 1) / 2) / (w / 2)
            ny = (y - (h - 1) / 2) / (h / 2)
            d = math.sqrt(nx * nx + ny * ny) / math.sqrt(2)
            a = max(0.0, (d - 0.7) / 0.3)
            alpha = int(round(min(1.0, a * a) * 4)) * 8
            px[x, y] = PAL["vignette"][:3] + (alpha,)
    return img


# ---------------------------------------------------------------- ground

def ground() -> Image.Image:
    rng = random.Random(2026)
    img = Image.new("RGBA", (WORLD_W, WORLD_H), PAL["snow0"])
    px = img.load()

    # Drifts: dithered blobs for natural snow variation.
    for _ in range(70):
        cx, cy = rng.uniform(0, WORLD_W), rng.uniform(0, WORLD_H)
        r = rng.randint(5, 14)
        for y in range(int(cy - r), int(cy + r) + 1):
            for x in range(int(cx - r), int(cx + r) + 1):
                if not (0 <= x < WORLD_W and 0 <= y < WORLD_H):
                    continue
                d = math.hypot(x - cx, y - cy) / r
                if d > 1:
                    continue
                if rng.random() < 0.55 * (1 - d) + 0.1:
                    px[x, y] = PAL["snow2"] if d < 0.5 and rng.random() < 0.4 else PAL["snow1"]
    # Grain.
    for y in range(WORLD_H):
        for x in range(WORLD_W):
            if rng.random() < 0.02:
                px[x, y] = PAL["snow2"]
    # Ice cracks.
    for _ in range(9):
        x, y = rng.uniform(0, WORLD_W), rng.uniform(0, WORLD_H)
        ang = rng.uniform(0, math.tau)
        for _ in range(rng.randint(8, 16)):
            if 0 <= int(x) < WORLD_W and 0 <= int(y) < WORLD_H:
                px[int(x), int(y)] = PAL["ice_d"] if rng.random() < 0.5 else PAL["ice"]
            ang += rng.uniform(-0.6, 0.6)
            x += math.cos(ang)
            y += math.sin(ang)
    # Contact shadows under decor (drawn before decor so sprites sit on them).
    shadows = [(54, 92, 9, 3), (118, 206, 10, 3), (270, 70, 10, 3), (330, 190, 9, 3), (40, 248, 10, 3),
               (300, 250, 11, 3), (96, 40, 10, 3), (360, 40, 10, 3), (232, 268, 11, 3),
               (84, 150, 8, 2), (236, 118, 11, 3), (320, 150, 6, 2), (160, 246, 11, 3), (372, 220, 7, 2),
               (20, 130, 6, 2), (200, 161, 30, 4)]
    for cx, cy, rx, ry in shadows:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if 0 <= x < WORLD_W and 0 <= y < WORLD_H:
                    if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1 and rng.random() < (0.3 if rx > 20 else 0.6):
                        px[x, y] = PAL["snow2"]
    # Packed path: a winding band with snow-dusted edges.
    waypoints = [(10, 292), (60, 262), (112, 240), (160, 214), (214, 196), (262, 176), (314, 150), (360, 120), (396, 96)]
    samples = []
    for (x0, y0), (x1, y1) in zip(waypoints, waypoints[1:]):
        n = int(max(abs(x1 - x0), abs(y1 - y0)))
        for i in range(n + 1):
            t = i / n
            samples.append((x0 + (x1 - x0) * t, y0 + (y1 - y0) * t))
    for radius, pick in ((7, "edge"), (6, "path1"), (5, "path0")):
        for sx, sy in samples:
            for y in range(int(sy) - radius - 1, int(sy) + radius + 2):
                for x in range(int(sx) - radius - 1, int(sx) + radius + 2):
                    if not (0 <= x < WORLD_W and 0 <= y < WORLD_H):
                        continue
                    d = math.hypot(x - sx, y - sy)
                    if d > radius:
                        continue
                    if pick == "edge":
                        if d < 5.5:
                            continue
                        px[x, y] = PAL["snow2"] if rng.random() < 0.6 else PAL["snow1"]
                    else:
                        px[x, y] = PAL[pick]
    # Scattered pebbles on the path.
    for _ in range(26):
        sx, sy = samples[rng.randrange(len(samples))]
        x, y = int(sx + rng.uniform(-4, 4)), int(sy + rng.uniform(-3, 3))
        if 0 <= x < WORLD_W - 1 and 0 <= y < WORLD_H - 1:
            px[x, y] = PAL["stone0"]
            px[x, y + 1] = PAL["stone1"]
            px[x + 1, y + 1] = PAL["stone1"]
    # Flagstone pad in front of the arch.
    for row, gy in enumerate(range(158, 172, 4)):
        for gx in range(174 + (row % 2) * 4, 226, 8):
            for y in range(gy, gy + 3):
                for x in range(gx, gx + 7):
                    if 0 <= x < WORLD_W and 0 <= y < WORLD_H:
                        px[x, y] = PAL["flag"] if rng.random() < 0.8 else PAL["snow1"]
            for x in range(gx, gx + 7):
                if 0 <= x < WORLD_W and gy + 3 < WORLD_H:
                    px[x, gy + 3] = PAL["snow2"]
    return img


# ---------------------------------------------------------------- scene writer

DECOR = {
    "pine_a": ("conifer", (24, 40, 4, 22, 0.6, 11)),
    "pine_b": ("conifer", (28, 32, 3, 26, 0.8, 23)),
    "pine_c": ("conifer", (30, 46, 5, 22, 0.4, 37)),
    "rock_a": ("rock", (14, 10, 3, 0.45)),
    "rock_b": ("rock", (20, 12, 5, 0.4)),
    "rock_c": ("rock", (10, 8, 9, 0.4)),
    "tuft_a": ("tuft", (7, 6, 17)),
    "tuft_b": ("tuft", (9, 7, 29)),
    "shrub_a": ("shrub", (12, 9, 41)),
    "arch_ruin": ("arch", None),
}

PLACEMENTS = [
    ("pine_a", (54, 92)), ("pine_b", (118, 206)), ("pine_c", (270, 70)), ("pine_a", (330, 190)),
    ("pine_c", (40, 248)), ("pine_b", (300, 250)), ("pine_c", (96, 40)), ("pine_a", (360, 40)),
    ("pine_b", (232, 268)),
    ("rock_a", (84, 150)), ("rock_b", (236, 118)), ("rock_c", (320, 150)), ("rock_b", (160, 246)),
    ("rock_a", (372, 220)), ("rock_c", (20, 130)),
    ("shrub_a", (140, 120)), ("shrub_a", (250, 205)), ("shrub_a", (60, 190)), ("shrub_a", (350, 100)),
    ("tuft_a", (105, 172)), ("tuft_b", (178, 228)), ("tuft_a", (268, 132)), ("tuft_b", (210, 100)),
    ("tuft_a", (20, 215)), ("tuft_b", (340, 280)), ("tuft_a", (300, 205)), ("tuft_b", (78, 110)),
    ("arch_ruin", (200, 160)),
]

# Collision rectangles relative to each sprite's base point: (size_w, size_h, center_x, center_y).
COLLISION = {
    "pine": [(4, 4, 0, -2)],
    "rock": "rock",
    "arch": [(12, 8, -22, -4), (12, 8, 22, -4)],
}

PLAYER_START = (200, 204)
PLAYER_FRAME = (16, 24)


def build_images():
    out = {}
    for name, spec in DECOR.items():
        kind, args = spec
        if kind == "conifer":
            w, h, tiers, maxw, snow, seed = args
            out[name] = conifer(w, h, tiers, maxw, snow, seed)
        elif kind == "rock":
            w, h, seed, cap = args
            out[name] = rock(w, h, seed, cap)
        elif kind == "tuft":
            w, h, seed = args
            out[name] = tuft(w, h, seed)
        elif kind == "shrub":
            w, h, seed = args
            out[name] = frozen_shrub(w, h, seed)
        elif kind == "arch":
            out[name] = arch_ruin()
    return out


def fmt_float(v):
    return f"{v:g}"


def write_scene(sizes):
    ext = []  # (id, type, path)
    ext_ids = {}

    def tex(path):
        if path not in ext_ids:
            ext_id = f"tex_{len(ext_ids) + 1}"
            ext_ids[path] = ext_id
            ext.append((ext_id, "Texture2D", path))
        return f'ExtResource("{ext_ids[path]}")'

    script_ref = 'ExtResource("script_explorer")'
    ext.append(("script_explorer", "Script", "res://scripts/prototype/explorer_prototype.gd"))
    subs = []
    shape_count = [0]

    def rect_shape(w, h):
        shape_count[0] += 1
        sid = f"shape_{shape_count[0]}"
        subs.append(f'[sub_resource type="RectangleShape2D" id="{sid}"]\nsize = Vector2({fmt_float(w)}, {fmt_float(h)})\n')
        return f'SubResource("{sid}")'

    nodes = []

    def node(name, typ, parent=None, props=()):
        head = f'[node name="{name}" type="{typ}"'
        if parent is not None:
            head += f' parent="{parent}"'
        head += "]"
        body = "\n".join(f"{k} = {v}" for k, v in props)
        nodes.append(head + ("\n" + body if body else ""))

    node("FrostlinePrototype", "Node2D")
    node("Ground", "Sprite2D", ".", [("texture", tex("res://assets/prototype/ground_snowfield.png")),
                                      ("centered", "false")])
    node("Lighting", "CanvasModulate", ".", [("color", "Color(0.8, 0.88, 1, 1)")])
    node("World", "Node2D", ".", [("y_sort_enabled", "true")])

    for i, (kind, (bx, by)) in enumerate(PLACEMENTS):
        name = f"{kind}_{i:02d}"
        parent = "World"
        node(name, "Node2D", parent, [("position", f"Vector2({bx}, {by})")])
        w, h = sizes[kind]
        tex_path = f"res://assets/prototype/{kind}.png"
        node("Sprite", "Sprite2D", f"{parent}/{name}",
             [("texture", tex(tex_path)), ("centered", "false"),
              ("offset", f"Vector2({-(w // 2)}, {-h})")])
        if kind.startswith("pine"):
            shapes = [(4, 4, 0, -2)]
        elif kind.startswith("rock"):
            shapes = [(round(w * 0.6), 4, 0, -2)]
        elif kind == "arch_ruin":
            shapes = [(12, 8, -22, -4), (12, 8, 22, -4)]
        else:
            shapes = []
        for j, (sw, sh, cx_, cy_) in enumerate(shapes):
            node(f"Body{j}", "StaticBody2D", f"{parent}/{name}")
            node("Shape", "CollisionShape2D", f"{parent}/{name}/Body{j}",
                 [("position", f"Vector2({cx_}, {cy_})"), ("shape", rect_shape(sw, sh))])

    # Explorer, with camera and snowfall attached.
    pw, ph = PLAYER_FRAME
    node("Explorer", "CharacterBody2D", "World",
         [("position", f"Vector2({PLAYER_START[0]}, {PLAYER_START[1]})"), ("script", script_ref)])
    node("Sprite", "Sprite2D", "World/Explorer",
         [("texture", tex("res://assets/prototype/explorer_sheet.png")), ("centered", "false"),
          ("offset", f"Vector2({-(pw // 2)}, {-ph})"), ("hframes", "3"), ("vframes", "4")])
    node("Shape", "CollisionShape2D", "World/Explorer",
         [("position", "Vector2(0, -2)"), ("shape", rect_shape(8, 4))])
    node("Camera", "Camera2D", "World/Explorer",
         [("position", "Vector2(0, -12)"), ("position_smoothing_enabled", "true"),
          ("position_smoothing_speed", "6"), ("limit_left", "0"), ("limit_top", "0"),
          ("limit_right", str(WORLD_W)), ("limit_bottom", str(WORLD_H))])
    node("Snowfall", "CPUParticles2D", "World/Explorer",
         [("position", "Vector2(0, -60)"), ("z_index", "5"), ("local_coords", "false"),
          ("amount", "40"), ("lifetime", "7"), ("preprocess", "7"),
          ("texture", tex("res://assets/prototype/snowflake.png")),
          ("emission_shape", "3"), ("emission_rect_extents", "Vector2(190, 120)"),
          ("direction", "Vector2(0.2, 1)"), ("spread", "10"),
          ("gravity", "Vector2(2, 12)"), ("initial_velocity_min", "3"), ("initial_velocity_max", "8"),
          ("scale_amount_min", "0.7"), ("scale_amount_max", "1"),
          ("color", "Color(0.95, 0.98, 1, 0.5)")])

    # Invisible world bounds.
    node("Bounds", "StaticBody2D", ".")
    for k, (sx, sy, sw, sh) in enumerate([(200, -4, 400, 8), (200, 304, 400, 8),
                                           (-4, 150, 8, 300), (404, 150, 8, 300)]):
        node(f"Wall{k}", "CollisionShape2D", "Bounds",
             [("position", f"Vector2({sx}, {sy})"), ("shape", rect_shape(sw, sh))])

    # Vignette overlay on its own layer.
    node("Vignette", "CanvasLayer", ".", [("layer", "10")])
    node("Image", "TextureRect", "Vignette",
         [("texture", tex("res://assets/prototype/vignette.png")), ("size", "Vector2(320, 180)"),
          ("stretch_mode", "0"), ("mouse_filter", "2")])

    head = f'[gd_scene format=3]\n'
    ext_lines = [
        f'[ext_resource type="{t}" path="{p}" id="{i}"]' for (i, t, p) in ext
    ]
    # Ensure Script ext_resource uses its correct type line.
    text = head + "\n".join(ext_lines) + "\n\n" + "\n".join(subs) + "\n" + "\n\n".join(nodes) + "\n"
    SCENE.parent.mkdir(parents=True, exist_ok=True)
    SCENE.write_text(text, encoding="utf-8")


def main():
    ART.mkdir(parents=True, exist_ok=True)
    PREVIEW.mkdir(parents=True, exist_ok=True)
    images = build_images()
    images["explorer_sheet"] = explorer_sheet()
    images["snowflake"] = snowflake()
    images["ground_snowfield"] = ground()
    images["vignette"] = vignette(320, 180)

    for name, img in images.items():
        img.save(ART / f"{name}.png", optimize=False)

    sizes = {k: images[k].size for k in DECOR}
    write_scene(sizes)

    # Enlarged nearest-neighbour previews of each sprite.
    for name in list(DECOR) + ["explorer_sheet"]:
        img = images[name]
        big = img.resize((img.width * PREVIEW_SCALE, img.height * PREVIEW_SCALE), Image.Resampling.NEAREST)
        bg = Image.new("RGBA", big.size, (120, 150, 180, 255))
        bg.alpha_composite(big)
        bg.convert("RGB").save(PREVIEW / f"{name}_x{PREVIEW_SCALE}.png")

    # Contact sheet: every sprite on one snow-coloured board, integer-scaled.
    names = list(DECOR) + ["explorer_sheet"]
    cell = 120
    cols = 4
    rows = math.ceil(len(names) / cols)
    sheet_img = Image.new("RGBA", (cols * cell, rows * cell), PAL["snow1"])
    for i, name in enumerate(names):
        img = images[name]
        scale = max(1, min(4, (cell - 16) // max(img.width, img.height)))
        big = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        x = (i % cols) * cell + (cell - big.width) // 2
        y = (i // cols) * cell + (cell - big.height) // 2
        sheet_img.alpha_composite(big, (x, y))
    SHEET.parent.mkdir(parents=True, exist_ok=True)
    sheet_img.convert("RGB").save(SHEET)
    print("generated", len(images), "images and", SCENE.name)


if __name__ == "__main__":
    main()
