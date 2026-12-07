"""Phase 00.3 review sheets (display only; the art itself is not changed here).

Outputs in docs/phase003/review/:
  explorer_32x48_vs_40x56_x6.png  old 32x48 (box downscale) vs new 40x56 (mode downscale), 6x nearest
  contact_sheet_terrain_assets.png  every asset of the test at native size on one board, 4x nearest
  native_640x360_x3.png              3x nearest of the engine capture (copied from docs/phase003/screens)

Usage (project root):
  tools/sprite-gen/.venv/Scripts/python.exe tools/art/make_phase003_review.py
"""

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
CAND2 = ROOT / "assets" / "candidates" / "phase002" / "native"
CAND3 = ROOT / "assets" / "candidates" / "phase003" / "native"
SCREEN = ROOT / "docs" / "phase003" / "screens" / "phase002_native_640x360.png"
OUT = ROOT / "docs" / "phase003" / "review"
BG = (120, 150, 180)


def nearest(img: Image.Image, s: int) -> Image.Image:
    return img.resize((img.width * s, img.height * s), Image.Resampling.NEAREST)


def labelled_row(items, scale, gap=24, title_h=26):
    tiles = [(label, nearest(Image.open(p).convert("RGBA"), scale)) for label, p in items]
    w = sum(t.width for _, t in tiles) + gap * (len(tiles) + 1)
    h = max(t.height for _, t in tiles) + title_h + gap
    board = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(board)
    x = gap
    for label, t in tiles:
        board.paste(t.convert("RGB"), (x, title_h + gap // 2), t)
        d.text((x, 6), label, fill=(255, 255, 255))
        x += t.width + gap
    return board


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    cmp_board = labelled_row([
        ("explorer 32x48 (box, Phase 00.2)", CAND2 / "explorer_native.png"),
        ("explorer 32x48 (mode)", CAND3 / "explorer_32x48_modedown.png"),
        ("explorer 40x56 (mode, Phase 00.3)", CAND3 / "explorer_40x56.png"),
    ], 6)
    cmp_board.save(OUT / "explorer_32x48_vs_40x56_x6.png")

    sheet = labelled_row([
        ("conifer 80x112", CAND2 / "conifer_native.png"),
        ("arch 128x112", CAND2 / "arch_native.png"),
        ("explorer 40x56", CAND3 / "explorer_40x56.png"),
        ("rock a", CAND3 / "rock_snow_a.png"),
        ("rock b", CAND3 / "rock_snow_b.png"),
        ("berry bush a", CAND3 / "berry_bush_a.png"),
        ("berry bush b", CAND3 / "berry_bush_b.png"),
    ], 4, gap=20)
    terrain = Image.open(CAND3 / "terrain_snow_640x360.png").convert("RGB")
    terrain_small = terrain.resize((320, 180), Image.Resampling.NEAREST)
    board = Image.new("RGB", (max(sheet.width, 320 + 40), sheet.height + 200 + 30), BG)
    board.paste(sheet, (0, 0))
    board.paste(terrain_small, (20, sheet.height + 30))
    ImageDraw.Draw(board).text((360, sheet.height + 30), "terrain sample 640x360 shown at 1/2 (nearest)", fill=(255, 255, 255))
    board.save(OUT / "contact_sheet_terrain_assets.png")

    if SCREEN.exists():
        Image.open(SCREEN).convert("RGB").resize((1920, 1080), Image.Resampling.NEAREST).save(OUT / "native_640x360_x3.png")
    print("wrote review sheets to", OUT)


if __name__ == "__main__":
    main()
