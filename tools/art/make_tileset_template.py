"""Empty layout template for the snow terrain TileSet (Phase 00.4). CONTAINS NO ARTWORK.

Writes a 256x256 RGBA atlas of 16x16 cells with a faint 1 px guide on each cell border, so an
artist can paint inside the grid. Cell slots are defined in docs/art/TILESET_SPEC.md.
The template must never be shipped or imported as terrain: its guide lines are not art.

Usage (project root):
  tools/sprite-gen/.venv/Scripts/python.exe tools/art/make_tileset_template.py
"""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets" / "tileset_template" / "snow_tileset_layout_16x16_TEMPLATE_NO_ART.png"
CELL = 16
COLS = 16
ROWS = 16
GUIDE = (160, 180, 200, 90)


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    size = CELL * COLS
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    px = img.load()
    for c in range(COLS):
        for r in range(ROWS):
            x0, y0 = c * CELL, r * CELL
            for i in range(CELL):
                px[x0 + i, y0] = GUIDE
                px[x0, y0 + i] = GUIDE
    img.save(OUT)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
