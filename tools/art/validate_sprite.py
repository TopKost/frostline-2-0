"""Validate a hand-made pixel-art PNG before it enters Godot.

Checks: RGBA mode, native size (optional), transparent corners, clean (binary) alpha,
colour count, bottom-centre alignment, and writes a native copy plus a nearest-neighbour preview.
This script only reads pixels and writes previews. It does not draw or change artwork.

Usage (from the project root):
  tools/sprite-gen/.venv/Scripts/python.exe tools/art/validate_sprite.py <png> [<png> ...]
      [--expect-size 40x52] [--max-colours 32] [--preview-scale 4] [--out-dir docs/art/validation]
"""

import argparse
import json
from collections import Counter
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]


def analyse(path: Path, expect_size, max_colours: int, preview_scale: int, out_dir: Path) -> dict:
    src = Image.open(path)
    report = {"file": path.name, "source_mode": src.mode, "size": list(src.size), "issues": []}
    rgba = src.convert("RGBA")
    w, h = rgba.size
    px = rgba.load()

    if src.mode != "RGBA":
        report["issues"].append(f"source mode is {src.mode}, expected RGBA with a transparent background")
    if expect_size and (w, h) != expect_size:
        report["issues"].append(f"size {w}x{h} differs from expected {expect_size[0]}x{expect_size[1]}")

    corners = [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]
    report["transparent_corners"] = all(px[x, y][3] == 0 for x, y in corners)
    if not report["transparent_corners"]:
        report["issues"].append("a corner pixel is not transparent")

    colours = Counter()
    semi = 0
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a == 0:
                continue
            if a < 255:
                semi += 1
            else:
                opaque += 1
                colours[(r, g, b)] += 1
    report["opaque_pixels"] = opaque
    report["semi_transparent_pixels"] = semi
    report["distinct_colours"] = len(colours)
    if semi:
        report["issues"].append(f"{semi} semi-transparent pixels (use hard alpha for pixel art unless intended)")
    if len(colours) > max_colours:
        report["issues"].append(f"{len(colours)} colours exceeds the {max_colours}-colour limit")

    bbox = rgba.split()[3].getbbox()
    report["content_bbox"] = list(bbox) if bbox else None
    if bbox:
        left, top, right, bottom = bbox
        centre_offset = ((left + right - 1) / 2) - ((w - 1) / 2)
        report["centre_x_offset_px"] = round(centre_offset, 2)
        report["lowest_row"] = bottom - 1
        report["bottom_margin_px"] = h - bottom
        if abs(centre_offset) > 1.0:
            report["issues"].append(f"content is {centre_offset:+.1f}px off canvas centre (check pivot alignment)")
    else:
        report["issues"].append("image is fully transparent")

    out_dir.mkdir(parents=True, exist_ok=True)
    preview = rgba.resize((w * preview_scale, h * preview_scale), Image.Resampling.NEAREST)
    backdrop = Image.new("RGBA", preview.size, (120, 150, 180, 255))
    backdrop.alpha_composite(preview)
    backdrop.convert("RGB").save(out_dir / f"{path.stem}_x{preview_scale}.png")
    report["preview"] = f"{path.stem}_x{preview_scale}.png"
    report["verdict"] = "PASS" if not report["issues"] else "REVIEW"
    return report


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("files", nargs="+", type=Path)
    parser.add_argument("--expect-size", type=str, default=None, help="WxH, for example 40x52")
    parser.add_argument("--max-colours", type=int, default=32)
    parser.add_argument("--preview-scale", type=int, default=4)
    parser.add_argument("--out-dir", type=Path, default=ROOT / "docs" / "art" / "validation")
    args = parser.parse_args()
    expect = tuple(int(v) for v in args.expect_size.lower().split("x")) if args.expect_size else None
    reports = [analyse(p, expect, args.max_colours, args.preview_scale, args.out_dir) for p in args.files]
    (args.out_dir / "validation_report.json").write_text(json.dumps(reports, indent=2), encoding="utf-8")
    for r in reports:
        print(f"{r['verdict']:6} {r['file']} size={r['size'][0]}x{r['size'][1]} colours={r['distinct_colours']} "
              f"semi={r['semi_transparent_pixels']} centre={r.get('centre_x_offset_px')}")
        for issue in r["issues"]:
            print(f"       - {issue}")


if __name__ == "__main__":
    main()
