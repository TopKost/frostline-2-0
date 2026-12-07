"""Write 4x nearest-neighbour enlargements of the in-engine captures for visual review.

Run from the project root:
  tools/sprite-gen/.venv/Scripts/python.exe tools/pixel_art/enlarge_captures.py
"""

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SCREENS = ROOT / "docs" / "prototype" / "screens"
SCALE = 4


def main() -> None:
    for shot in sorted(SCREENS.glob("[0-9][0-9]_*.png")):
        if shot.stem.endswith(f"_x{SCALE}"):
            continue
        img = Image.open(shot).convert("RGB")
        big = img.resize((img.width * SCALE, img.height * SCALE), Image.Resampling.NEAREST)
        big.save(SCREENS / f"{shot.stem}_x{SCALE}.png")
        print("wrote", shot.stem + f"_x{SCALE}.png")


if __name__ == "__main__":
    main()
