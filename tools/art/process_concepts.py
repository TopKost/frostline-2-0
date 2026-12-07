"""Convert the Phase 00.2 concept renders into 640x360 native candidate sprites.

Method (no shapes are drawn; every output pixel comes from the concept):
  1. Hard-threshold the alpha: the concepts carry alpha 252-253 inside the figure and alpha 1-2 halo
     haze around it. Alpha >= 128 becomes 255, otherwise 0.
  2. Remove blue fringe pixels that touch transparency (the matting artefact visible on the
     conifer and arch edges).
  3. Crop to the opaque content bounding box.
  4. Area-average (box filter) down to the target height, with uniform scale, so proportions hold.
  5. Quantise the colours to a fixed palette size (median cut, no dithering).
  6. Re-threshold alpha on the downscaled coverage (>= 50% of the source block must be opaque).

Usage (project root):
  tools/sprite-gen/.venv/Scripts/python.exe tools/art/process_concepts.py <pack_reference_dir> <out_dir> <source_copy_dir>
"""

import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

# name -> (source file, target height, target width, palette colours)
JOBS = {
    "explorer": ("01_Winter_Explorer_CONCEPT.png", 48, 32, 24),
    "conifer": ("02_Snowy_Conifer_CONCEPT.png", 112, 80, 32),
    "arch": ("03_Ancient_Stone_Arch_CONCEPT.png", 112, 128, 32),
}


def threshold_alpha(rgba: np.ndarray) -> np.ndarray:
    out = rgba.copy()
    out[..., 3] = np.where(out[..., 3] >= 128, 255, 0)
    return out


def remove_blue_fringe(rgba: np.ndarray) -> tuple[np.ndarray, int]:
    alpha = rgba[..., 3]
    opaque = alpha == 255
    padded = np.pad(opaque, 1, constant_values=False)
    touches_clear = ~(padded[:-2, 1:-1] & padded[2:, 1:-1] & padded[1:-1, :-2] & padded[1:-1, 2:])
    r, g, b = rgba[..., 0].astype(int), rgba[..., 1].astype(int), rgba[..., 2].astype(int)
    blue_fringe = opaque & touches_clear & (b - r > 60) & (b > 150)
    out = rgba.copy()
    out[blue_fringe, 3] = 0
    return out, int(blue_fringe.sum())


def crop_to_content(rgba: np.ndarray) -> np.ndarray:
    ys, xs = np.where(rgba[..., 3] > 0)
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def box_downscale(rgba: np.ndarray, out_w: int, out_h: int) -> np.ndarray:
    """Area-average the opaque colours and coverage into out_w x out_h."""
    m = (rgba[..., 3] == 255).astype(np.float32)
    channels = []
    for c in range(3):
        src = Image.fromarray((rgba[..., c].astype(np.float32) * m), mode="F")
        channels.append(np.array(src.resize((out_w, out_h), Image.Resampling.BOX)))
    cover = np.array(Image.fromarray(m, mode="F").resize((out_w, out_h), Image.Resampling.BOX))
    with np.errstate(invalid="ignore", divide="ignore"):
        rgb = np.stack([np.where(cover > 0, ch / cover, 0) for ch in channels], axis=-1)
    out = np.zeros((out_h, out_w, 4), dtype=np.uint8)
    out[..., :3] = np.clip(np.round(rgb), 0, 255).astype(np.uint8)
    out[..., 3] = np.where(cover >= 0.5, 255, 0).astype(np.uint8)
    return out


def quantise(rgba: np.ndarray, colours: int) -> np.ndarray:
    alpha = rgba[..., 3].copy()
    rgb_img = Image.fromarray(rgba[..., :3], mode="RGB")
    q = rgb_img.quantize(colors=colours, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")
    out = np.array(q)
    result = np.zeros_like(rgba)
    result[..., :3] = out
    result[..., 3] = alpha
    return result


def remove_small_islands(rgba: np.ndarray, max_size: int = 4) -> tuple[np.ndarray, int]:
    """Clear opaque islands of max_size pixels or fewer (4-connected), which are background specks."""
    from collections import deque

    alpha = rgba[..., 3] > 0
    h, w = alpha.shape
    seen = np.zeros_like(alpha, dtype=bool)
    out = rgba.copy()
    removed = 0
    for y in range(h):
        for x in range(w):
            if alpha[y, x] and not seen[y, x]:
                comp = [(y, x)]
                seen[y, x] = True
                q = deque([(y, x)])
                while q:
                    cy, cx = q.popleft()
                    for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                        if 0 <= ny < h and 0 <= nx < w and alpha[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            comp.append((ny, nx))
                            q.append((ny, nx))
                if len(comp) <= max_size:
                    for cy, cx in comp:
                        out[cy, cx, 3] = 0
                    removed += 1
    return out, removed


def process(name: str, src: Path, out_dir: Path, target_h: int, target_w: int, colours: int) -> dict:
    img = np.array(Image.open(src).convert("RGBA"))
    img = threshold_alpha(img)
    img, fringe = remove_blue_fringe(img)
    crop = crop_to_content(img)
    ch, cw = crop.shape[:2]
    scale_w = cw * target_h / ch
    # Uniform scale: height is the constraint; the width must land on the target width.
    down = box_downscale(crop, round(scale_w), target_h)
    down = quantise(down, colours)
    canvas = np.zeros((target_h, target_w, 4), dtype=np.uint8)
    dw = down.shape[1]
    x0 = max(0, (target_w - dw) // 2)
    if dw > target_w:
        x0 = 0
        down = down[:, :target_w]
        dw = target_w
    canvas[:, x0:x0 + dw] = down[:, :dw]
    canvas, islands_removed = remove_small_islands(canvas, max_size=4)
    out_path = out_dir / f"{name}_native.png"
    Image.fromarray(canvas, mode="RGBA").save(out_path)
    opaque_colours = len(np.unique(canvas[canvas[..., 3] == 255][:, :3], axis=0))
    return {
        "name": name,
        "source": src.name,
        "source_size": [int(img.shape[1]), int(img.shape[0])],
        "content_crop": [int(cw), int(ch)],
        "resampled_to": [int(dw), int(target_h)],
        "canvas": [target_w, target_h],
        "uniform_scale_factor": round(target_h / ch, 5),
        "blue_fringe_pixels_removed": fringe,
        "stray_islands_removed_(<=4px)": islands_removed,
        "palette_colours_requested": colours,
        "distinct_colours_used": int(opaque_colours),
        "output": out_path.name,
    }


def main() -> None:
    src_dir = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    originals = Path(sys.argv[3])
    out_dir.mkdir(parents=True, exist_ok=True)
    originals.mkdir(parents=True, exist_ok=True)
    records = []
    for name, (fname, th, tw, col) in JOBS.items():
        shutil.copy2(src_dir / fname, originals / fname)
        records.append(process(name, src_dir / fname, out_dir, th, tw, col))
    (out_dir.parent / "processing_log.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
    for r in records:
        print(r["name"], r["resampled_to"], "canvas", r["canvas"], "colours", r["distinct_colours_used"],
              "fringe", r["blue_fringe_pixels_removed"])


if __name__ == "__main__":
    main()
