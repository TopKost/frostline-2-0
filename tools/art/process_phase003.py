"""Phase 00.3 processing: explorer candidates, concept-derived props and a snowy terrain sample.

Everything is derived from the approved concepts in art_source/, except the terrain's dither
pattern and shadows, which are generated (see docs/phase003/PHASE_00_3_QUALITY_REPORT.md).

Explorer method ("mode downscale"): the concept is cropped to its figure, colour-quantised to 48 colours,
then each output pixel takes the most frequent colour inside its source block. This keeps colours
crisp instead of averaging them into mud. It is still a reduction of the concept, not hand-drawn art.

Usage (project root):
  tools/sprite-gen/.venv/Scripts/python.exe tools/art/process_phase003.py
"""

import random
from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CONCEPTS = ROOT / "art_source" / "phase002" / "source_concepts"
OUT = ROOT / "assets" / "candidates" / "phase003" / "native"
ARCH_CONCEPT = CONCEPTS / "03_Ancient_Stone_Arch_CONCEPT.png"
CONIFER_CONCEPT = CONCEPTS / "02_Snowy_Conifer_CONCEPT.png"
EXPLORER_CONCEPT = CONCEPTS / "01_Winter_Explorer_CONCEPT.png"

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], dtype=np.float32) / 16.0


def load_rgba(path: Path) -> np.ndarray:
    a = np.array(Image.open(path).convert("RGBA"))
    a[..., 3] = np.where(a[..., 3] >= 128, 255, 0)
    return a


def crop_bbox(a: np.ndarray) -> np.ndarray:
    ys, xs = np.where(a[..., 3] > 0)
    return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def quantise(a: np.ndarray, colours: int) -> np.ndarray:
    base = Image.fromarray(a[..., :3], mode="RGB")
    q = np.array(base.quantize(colors=colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB"))
    out = a.copy()
    out[..., :3] = q
    return out


def mode_downscale(a: np.ndarray, out_w: int, out_h: int) -> np.ndarray:
    """Each output pixel takes the most frequent opaque colour in its source block."""
    h, w = a.shape[:2]
    ys = np.linspace(0, h, out_h + 1)
    xs = np.linspace(0, w, out_w + 1)
    out = np.zeros((out_h, out_w, 4), dtype=np.uint8)
    for j in range(out_h):
        y0, y1 = int(ys[j]), max(int(ys[j + 1]), int(ys[j]) + 1)
        for i in range(out_w):
            x0, x1 = int(xs[i]), max(int(xs[i + 1]), int(xs[i]) + 1)
            block = a[y0:y1, x0:x1].reshape(-1, 4)
            opaque = block[block[:, 3] == 255]
            if len(opaque) * 2 < len(block):
                continue
            colour, _ = Counter(map(tuple, opaque[:, :3].tolist())).most_common(1)[0]
            out[j, i, :3] = colour
            out[j, i, 3] = 255
    return out


def place_centred(sprite: np.ndarray, canvas_w: int, canvas_h: int) -> np.ndarray:
    canvas = np.zeros((canvas_h, canvas_w, 4), dtype=np.uint8)
    x0 = (canvas_w - sprite.shape[1]) // 2
    canvas[canvas_h - sprite.shape[0]:, x0:x0 + sprite.shape[1]] = sprite
    return canvas


def explorer(size_w: int, size_h: int, colours: int = 28) -> np.ndarray:
    fig = crop_bbox(load_rgba(EXPLORER_CONCEPT))
    fig = quantise(fig, colours)
    width = round(fig.shape[1] * size_h / fig.shape[0])
    small = mode_downscale(fig, width, size_h)
    return place_centred(small, size_w, size_h)


def crop_prop(src: Path, box, out_w: int, out_h: int, colours: int = 24) -> np.ndarray:
    a = load_rgba(src)
    x0, y0, x1, y1 = box
    region = a[y0:y1, x0:x1]
    region = crop_bbox(region)
    region = quantise(region, colours)
    scale = min(out_w / region.shape[1], out_h / region.shape[0])
    w = max(1, round(region.shape[1] * scale))
    h = max(1, round(region.shape[0] * scale))
    small = mode_downscale(region, w, h)
    return place_centred(small, out_w, out_h)


def snow_palette() -> list:
    """Four snow tones sampled from the arch concept's sunlit snow and shadowed snow."""
    a = load_rgba(ARCH_CONCEPT)
    bright = a[960:1080, 700:1000]
    bright = bright[bright[..., 3] == 255][:, :3]
    img = Image.fromarray(bright.reshape(-1, 1, 3).astype(np.uint8), mode="RGB")
    q = img.quantize(colors=6, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    cols = sorted({tuple(c) for c in np.array(q).reshape(-1, 3).tolist()}, key=lambda c: sum(c), reverse=True)
    # Lightest, light, mid, shadow (fixed slots so the terrain has four clear levels).
    picks = [cols[0], cols[min(1, len(cols) - 1)], cols[min(3, len(cols) - 1)], cols[-1]]
    return [tuple(p) + (255,) for p in picks]


def smooth_field(rng: random.Random, w: int, h: int, cells_x: int, cells_y: int) -> np.ndarray:
    grid = np.array([[rng.random() for _ in range(cells_x + 1)] for _ in range(cells_y + 1)], dtype=np.float32)
    ys = np.linspace(0, cells_y, h)
    xs = np.linspace(0, cells_x, w)
    field = np.zeros((h, w), dtype=np.float32)
    for j, yy in enumerate(ys):
        y0 = min(int(yy), cells_y - 1)
        ty = yy - y0
        ty = ty * ty * (3 - 2 * ty)
        for i, xx in enumerate(xs):
            x0 = min(int(xx), cells_x - 1)
            tx = xx - x0
            tx = tx * tx * (3 - 2 * tx)
            top = grid[y0, x0] * (1 - tx) + grid[y0, x0 + 1] * tx
            bot = grid[y0 + 1, x0] * (1 - tx) + grid[y0 + 1, x0 + 1] * tx
            field[j, i] = top * (1 - ty) + bot * ty
    return field


def terrain(w: int = 640, h: int = 360) -> np.ndarray:
    rng = random.Random(3003)
    pal = snow_palette()
    field = smooth_field(rng, w, h, 8, 5)
    drift = smooth_field(rng, w, h, 4, 3)
    yy, xx = np.mgrid[0:h, 0:w]
    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[..., 3] = 255

    # Base snow: low-frequency value, ordered-dithered into four tones (no random speckle).
    # Low contrast: most of the field stays in the two light tones, drifts step down gently.
    level = 0.5 + (field - 0.5) * 0.45 + (drift - 0.5) * 0.25 + (yy / h - 0.5) * 0.15
    level = np.clip(level, 0, 0.999) * 3.0
    base = np.floor(level + BAYER4[yy % 4, xx % 4] * 0.5).astype(int)
    base = np.clip(base, 0, 3)
    for k in range(4):
        out[base == k, :3] = pal[k][:3]

    # Packed path: a winding band from the bottom-left to the right edge.
    pts = [(-10, 352), (90, 336), (180, 322), (270, 312), (330, 308), (410, 316), (520, 330), (660, 344)]
    dist = np.full((h, w), 1e9, dtype=np.float32)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for t in np.linspace(0, 1, 400):
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            d = np.hypot(xx - px, yy - py)
            dist = np.minimum(dist, d)
    core = dist < 9.0
    edge = (dist >= 9.0) & (dist < 13.0) & (BAYER4[yy % 4, xx % 4] < 0.6)
    out[core, :3] = pal[0][:3]
    out[edge, :3] = pal[2][:3]

    # Pixel-consistent contact shadows under the placed sprites (dithered, not blurred).
    shadows = [(170, 250, 34, 6), (440, 250, 46, 6), (320, 300, 14, 4), (260, 268, 9, 3), (470, 272, 9, 3),
               (120, 296, 8, 3), (560, 300, 10, 3), (360, 258, 7, 3)]
    for cx, cy, rx, ry in shadows:
        inside = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1.0
        dark = inside & (BAYER4[yy % 4, xx % 4] < 0.4) & (dist >= 9.0)
        out[dark, :3] = pal[3][:3]
    return out


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    e40 = explorer(40, 56)
    e32 = explorer(32, 48)
    Image.fromarray(e40, mode="RGBA").save(OUT / "explorer_40x56.png")
    Image.fromarray(e32, mode="RGBA").save(OUT / "explorer_32x48_modedown.png")

    rock_box = (600, 1130, 740, 1250)
    rock_b = crop_prop(CONIFER_CONCEPT, rock_box, 16, 12)
    Image.fromarray(rock_b, mode="RGBA").save(OUT / "rock_snow_a.png")
    rock_c = crop_prop(CONIFER_CONCEPT, (150, 1160, 340, 1300), 18, 12)
    Image.fromarray(rock_c, mode="RGBA").save(OUT / "rock_snow_b.png")
    bush_a = crop_prop(CONIFER_CONCEPT, (715, 1185, 865, 1305), 12, 12)
    Image.fromarray(bush_a, mode="RGBA").save(OUT / "berry_bush_a.png")
    bush_b = crop_prop(CONIFER_CONCEPT, (295, 1115, 425, 1215), 12, 12)
    Image.fromarray(bush_b, mode="RGBA").save(OUT / "berry_bush_b.png")

    Image.fromarray(terrain(), mode="RGBA").save(OUT / "terrain_snow_640x360.png")
    print("wrote phase 00.3 candidates to", OUT)


if __name__ == "__main__":
    main()
