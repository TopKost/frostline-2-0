"""Explorer candidate processing (Phase 00.3, kept by the owner's approval in Phase 00.4).

Processes the approved explorer concept directly into a 40x56 native candidate.
Method ("mode downscale"): crop to the figure, quantise to 28 colours, scale uniformly to the target height,
and take the most frequent colour in each source block. The 32x48 mode version is kept for method comparison.

Terrain, rocks, bushes and shadows were removed in Phase 00.4 (rejected). They are not generated here.

Usage (project root):
  tools/sprite-gen/.venv/Scripts/python.exe tools/art/process_phase003.py
"""

from collections import Counter
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
EXPLORER_CONCEPT = ROOT / "art_source" / "phase002" / "source_concepts" / "01_Winter_Explorer_CONCEPT.png"
OUT = ROOT / "assets" / "candidates" / "phase003" / "native"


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


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(explorer(40, 56), mode="RGBA").save(OUT / "explorer_40x56.png")
    Image.fromarray(explorer(32, 48), mode="RGBA").save(OUT / "explorer_32x48_modedown.png")
    print("wrote explorer candidates to", OUT)


if __name__ == "__main__":
    main()
