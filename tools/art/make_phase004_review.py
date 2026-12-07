"""Phase 00.4 review boards: before/after comparison and empty TileSet contact sheet.

Inputs (already in the repo):
  docs/phase003/screens/phase003_native_640x360.png   before: rejected procedural terrain
  docs/phase004/screens/phase004_native_640x360.png   after: terrain removed, sprites kept
  assets/tileset_template/snow_tileset_layout_16x16_TEMPLATE_NO_ART.png   empty layout (no art)

Outputs (docs/phase004/review/):
  before_after_640x360_x2.png
  tileset_template_contact_sheet_x3.png

Usage (project root):
  tools/sprite-gen/.venv/Scripts/python.exe tools/art/make_phase004_review.py
"""

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
BEFORE = ROOT / "docs" / "phase003" / "screens" / "phase003_native_640x360.png"
AFTER = ROOT / "docs" / "phase004" / "screens" / "phase004_native_640x360.png"
TEMPLATE = ROOT / "assets" / "tileset_template" / "snow_tileset_layout_16x16_TEMPLATE_NO_ART.png"
OUT = ROOT / "docs" / "phase004" / "review"
LABEL_H = 24


def labelled(img: Image.Image, text: str) -> Image.Image:
    canvas = Image.new("RGBA", (img.width, img.height + LABEL_H), (20, 20, 24, 255))
    canvas.paste(img, (0, LABEL_H))
    ImageDraw.Draw(canvas).text((8, 6), text, fill=(240, 240, 240, 255))
    return canvas


def before_after(scale: int) -> Image.Image:
    before = Image.open(BEFORE).convert("RGBA")
    after = Image.open(AFTER).convert("RGBA")
    before = before.resize((before.width * scale, before.height * scale), Image.NEAREST)
    after = after.resize((after.width * scale, after.height * scale), Image.NEAREST)
    left = labelled(before, "BEFORE (Phase 00.3): rejected procedural terrain")
    right = labelled(after, "AFTER (Phase 00.4): terrain removed, sprites kept")
    gap = 16
    board = Image.new("RGBA", (left.width + right.width + gap, max(left.height, right.height)), (20, 20, 24, 255))
    board.paste(left, (0, 0))
    board.paste(right, (left.width + gap, 0))
    return board


def template_sheet(scale: int) -> Image.Image:
    tpl = Image.open(TEMPLATE).convert("RGBA")
    # Solid backing so the guides are visible; this backing is not artwork.
    backing = Image.new("RGBA", tpl.size, (120, 120, 128, 255))
    backing.alpha_composite(tpl)
    big = backing.resize((tpl.width * scale, tpl.height * scale), Image.NEAREST)
    return labelled(big, "TileSet layout 16x16 - EMPTY TEMPLATE, NO TERRAIN ARTWORK")


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    before_after(2).save(OUT / "before_after_640x360_x2.png")
    template_sheet(3).save(OUT / "tileset_template_contact_sheet_x3.png")
    print("wrote review boards to", OUT)


if __name__ == "__main__":
    main()
