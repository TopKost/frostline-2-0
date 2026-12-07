"""Review outputs for the Phase 00.2 visual test (display only; nothing here changes the art).

1. 3x nearest-neighbour enlargement of the engine's native 640x360 capture.
2. Concept-vs-native comparison: each concept is scaled down to the native sprite's displayed height
   for viewing only, then placed beside the native sprite at 4x nearest-neighbour.
3. Stray-fragment check: counts opaque connected islands per sprite (4-connected), so leftover
   background specks or halo islands are reported rather than assumed absent.

Usage (project root):
  tools/sprite-gen/.venv/Scripts/python.exe tools/art/make_phase002_review.py <native_capture.png> <concept_dir> <candidates_dir> <out_dir>
"""

import sys
from collections import deque
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

SPRITES = [("explorer", "01_Winter_Explorer_CONCEPT.png"),
           ("conifer", "02_Snowy_Conifer_CONCEPT.png"),
           ("arch", "03_Ancient_Stone_Arch_CONCEPT.png")]


def islands(alpha: np.ndarray):
    h, w = alpha.shape
    seen = np.zeros_like(alpha, dtype=bool)
    sizes = []
    for y in range(h):
        for x in range(w):
            if alpha[y, x] and not seen[y, x]:
                q = deque([(y, x)])
                seen[y, x] = True
                n = 0
                while q:
                    cy, cx = q.popleft()
                    n += 1
                    for ny, nx in ((cy + 1, cx), (cy - 1, cx), (cy, cx + 1), (cy, cx - 1)):
                        if 0 <= ny < h and 0 <= nx < w and alpha[ny, nx] and not seen[ny, nx]:
                            seen[ny, nx] = True
                            q.append((ny, nx))
                sizes.append(n)
    return sizes


def main() -> None:
    capture, concept_dir, cand_dir, out_dir = (Path(p) for p in sys.argv[1:5])
    out_dir.mkdir(parents=True, exist_ok=True)

    native = Image.open(capture).convert("RGB")
    native.resize((native.width * 3, native.height * 3), Image.Resampling.NEAREST).save(out_dir / "native_640x360_x3.png")

    rows = []
    report_lines = []
    for name, concept_file in SPRITES:
        sprite = Image.open(cand_dir / f"{name}_native.png").convert("RGBA")
        alpha = np.array(sprite)[..., 3] > 0
        sizes = islands(alpha)
        stray = [s for s in sizes if s <= 4]
        report_lines.append(f"{name}: {len(sizes)} opaque islands, largest {max(sizes) if sizes else 0} px, "
                            f"stray islands (<=4 px): {len(stray)}")
        big = sprite.resize((sprite.width * 4, sprite.height * 4), Image.Resampling.NEAREST)
        concept = Image.open(concept_dir / concept_file).convert("RGBA")
        scale = big.height / concept.height
        concept_small = concept.resize((round(concept.width * scale), big.height), Image.Resampling.LANCZOS)
        row_w = concept_small.width + big.width + 60
        row = Image.new("RGBA", (row_w, big.height + 40), (120, 150, 180, 255))
        row.alpha_composite(concept_small, (10, 30))
        row.alpha_composite(big, (concept_small.width + 40, 30))
        ImageDraw.Draw(row).text((10, 8), f"{name}: concept (display only) | native 4x", fill=(255, 255, 255, 255))
        rows.append(row)
        big.convert("RGB").save(out_dir / f"{name}_native_x4.png")

    board_w = max(r.width for r in rows)
    board_h = sum(r.height for r in rows)
    board = Image.new("RGB", (board_w, board_h), (120, 150, 180))
    y = 0
    for r in rows:
        board.paste(r.convert("RGB"), (0, y))
        y += r.height
    board.save(out_dir / "concept_vs_native_comparison.png")
    (out_dir / "fragment_check.txt").write_text("\n".join(report_lines) + "\n", encoding="utf-8")
    print("\n".join(report_lines))


if __name__ == "__main__":
    main()
