# Asset quality control

Generation requires an approved brief and explicit approval for any paid provider. The project workflow processes existing, approved input offline. Keep candidate art, source sheets, and generated previews in a scratch directory outside Godot's imported paths. Ask the owner to approve the results before moving them into `assets/`.

## Windows workflow

Use `pwsh -NoProfile -File tools/sprite-gen/Invoke-SpriteGen.ps1 --help` from the project root. To restore the local CLI, check out Sprite Gen revision `42a5a497358b1647b2ac6d5b1a80d3dffdcaacf4` and install the package into `tools/sprite-gen/.venv` using Python 3.14. For example, use `uv venv --python 3.14 tools/sprite-gen/.venv` followed by `uv pip install --python tools/sprite-gen/.venv/Scripts/python.exe <reviewed-source-path>`.

1. For a transparent uniform grid, prefer `unpack-atlas --atlas <png> --grid <columns>x<rows> --cell <width>x<height> --out-dir <scratch>`. Keep the native dimensions. For a keyed source that needs cleanup, inspect `slice-sheet --help`. Compare the output to the source pixel grid because fitting can rescale or recenter it.
2. Inspect ordered frames at native size, then at integer zoom with nearest-neighbor sampling. Use `preview --run-dir <scratch>` or `compose-gif` for review. Check deliberate holds, loop seams, playback speed, and frame alignment.
3. Use `compose-atlas` to pack reviewed frames and record the cell rectangles and animation order. Check that the selected atlas region, frame size, and timing match the manifest. In Godot, use `AtlasTexture` regions in `SpriteFrames` for `AnimatedSprite2D` where appropriate. Use consistent import, filter, and padding settings across the set.
4. See the approved output against a test background in a real windowed Godot run. Capture the running game with `game_screenshot` and obtain owner review before integrating art.

## Checklist

- [ ] The brief defines perspective, scale, palette, silhouette, direction count, frame dimensions, pivot or ground line, and frame timing.
- [ ] Every production sheet is a transparent RGBA PNG at native resolution. Integer-sized previews use nearest-neighbor scaling.
- [ ] Frames use equal cell dimensions within an animation. Their pivots stay consistent, and their bounds avoid clipping, drift, and atlas bleed.
- [ ] Alpha is clean on light and dark backgrounds. No chroma halos, opaque background, alpha haze, or stray pixels.
- [ ] The silhouette, palette, volume, perspective, and anatomy remain coherent across poses and directions.
- [ ] In-motion review confirms state labels, frame order, hold lengths, transitions, and the loop seam.
- [ ] Atlas rectangles, frame timing, and import settings match the manifest. Review includes a real Godot screenshot at the intended integer scale.
- [ ] The owner reviewed and approved the art before integration.
