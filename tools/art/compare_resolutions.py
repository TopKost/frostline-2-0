"""Side-by-side comparison board for the 480x270 and 640x360 resolution tests.

Places the SAME set of approved sprites at native size on each canvas, using the same
fractional layout (so the composition is equivalent, not stretched). Each canvas is then shown
at an integer scale: 480x270 x4 = 1920x1080, 640x360 x3 = 1920x1080. Sprites are never resampled.

Usage (from the project root):
  tools/sprite-gen/.venv/Scripts/python.exe tools/art/compare_resolutions.py --sprites <dir> --out-dir <dir>
Layout is read from docs/art/comparison_configs.json.
"""

import argparse
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "docs" / "art" / "comparison_configs.json"


def compose(cfg: dict, sprites_dir: Path) -> Image.Image:
    w, h = cfg["viewport"]
    canvas = Image.new("RGBA", (w, h), tuple(cfg["background"]))
    for item in cfg["placements"]:
        sprite_path = sprites_dir / item["file"]
        sprite = Image.open(sprite_path).convert("RGBA")
        x = round(item["anchor_fx"] * w - sprite.width / 2)
        y = round(item["anchor_fy"] * h - sprite.height)
        canvas.alpha_composite(sprite, (x, y))
    return canvas


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sprites", type=Path, required=True, help="folder with the approved sprite PNGs")
    parser.add_argument("--out-dir", type=Path, required=True)
    args = parser.parse_args()
    configs = json.loads(CONFIG.read_text(encoding="utf-8"))
    args.out_dir.mkdir(parents=True, exist_ok=True)

    boards = []
    for cfg in configs["resolutions"]:
        native = compose(cfg, args.sprites)
        native.convert("RGB").save(args.out_dir / f"{cfg['id']}_native.png")
        scale = cfg["display_scale"]
        shown = native.resize((native.width * scale, native.height * scale), Image.Resampling.NEAREST)
        shown.convert("RGB").save(args.out_dir / f"{cfg['id']}_x{scale}.png")
        boards.append(shown)

    gap = 40
    board_w = sum(b.width for b in boards) + gap * (len(boards) - 1)
    board_h = max(b.height for b in boards)
    side = Image.new("RGB", (board_w, board_h), (30, 36, 50))
    x = 0
    for b in boards:
        side.paste(b.convert("RGB"), (x, 0))
        x += b.width + gap
    side.save(args.out_dir / "side_by_side.png")
    print("wrote", [c["id"] for c in configs["resolutions"]], "and side_by_side.png to", args.out_dir)


if __name__ == "__main__":
    main()
