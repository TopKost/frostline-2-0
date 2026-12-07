"""Plain winter ground for the isolated 640x360 visual test (placeholder, not character or set art).

Two flat snow tones with a dithered transition band and a sparse speckle, so the surface reads as snow
without adding any detail that could be mistaken for the sprites. Output: a 640x360 PNG.
Usage (project root): tools/sprite-gen/.venv/Scripts/python.exe tools/art/make_test_ground.py <out.png>
"""

import random
import sys
from pathlib import Path

from PIL import Image

LIGHT = (222, 234, 243, 255)
MID = (196, 216, 230, 255)
DEEP = (168, 192, 210, 255)


def main() -> None:
    out = Path(sys.argv[1])
    rng = random.Random(640)
    img = Image.new("RGBA", (640, 360), LIGHT)
    px = img.load()
    for y in range(360):
        for x in range(640):
            t = y / 359
            if t > 0.62:
                c = MID if rng.random() < (t - 0.62) * 2.2 else LIGHT
                if t > 0.85 and rng.random() < 0.5:
                    c = DEEP
            else:
                c = LIGHT
            if c == LIGHT and rng.random() < 0.01:
                c = MID
            px[x, y] = c
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print("wrote", out)


if __name__ == "__main__":
    main()
