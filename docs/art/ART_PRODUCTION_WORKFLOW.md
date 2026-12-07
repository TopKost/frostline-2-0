# FROSTLINE 2.0: art production workflow (hybrid, no paid generation)

Status: workflow prepared and verified on test files. **No production artwork exists yet.** The owner will supply three approved PNGs (snowy conifer, ancient stone arch, winter explorer). Those are the only inputs this workflow is meant to process.

## Method

1. **Drawing:** pixel art is drawn by hand in **LibreSprite 1.3** (open source, GPL). LibreSprite is an editor. It does not draw by itself. Every pixel of production art needs an artist's decision, or the owner's decision if the owner draws it.
2. **Source:** editable files are kept in `art_source/` as `.aseprite` or `.ase` (never deleted, never overwritten by exports).
3. **Export:** LibreSprite exports a PNG at native resolution. Transparency and nearest-neighbour scaling were verified (see below).
4. **Validation:** `tools/art/validate_sprite.py` checks each PNG (RGBA, native size, transparent corners, binary alpha, colour count, centre alignment) and writes a 4× nearest-neighbour preview. It only reads pixels. It does not change artwork.
5. **Extraction and atlases:** Sprite Gen's **offline** verbs handle sheet work: `unpack-atlas` (verified), `slice-sheet`, `compose-atlas`, `preview`, `inspect-motion`. Sprite Gen's generation verbs (`gen`, `gen-set`, `pixel-draw`, `video*`, `logo`) call paid providers and are **not used**.
6. **Comparison:** `tools/art/compare_resolutions.py` places the same approved sprites on the 480×270 and 640×360 canvases at native size, using the same fractional layout (see `docs/art/comparison_configs.json`). Each canvas is then shown at an integer scale to 1920×1080.

Not allowed in this workflow: procedural Pillow shapes as final art, resampling art to a different size, and any paid or external generation service.

## Verified tool checks

| Check | Result |
|---|---|
| LibreSprite installed from the official GitHub release v1.3 (`libresprite-v1.3-windows-x86_64.zip`), SHA-256 matched the published digest (`8408d2f9…75874`) | PASS |
| LibreSprite runs (`--version`, `--help`) | PASS (1.3) |
| PNG round-trip through LibreSprite batch mode (`-b file.png --save-as out.png`) | PASS: RGBA kept, pixels identical, transparent pixels stay transparent, semi-transparent alpha kept (128) |
| LibreSprite `--scale 4` nearest-neighbour | PASS: every 4×4 block is an exact copy of its source pixel. Opaque colours and alpha match. (Transparent-pixel RGB differs and is not visible) |
| Sprite Gen `unpack-atlas` on a 3×4 test sheet (16×24 cells) | PASS: 12 frames extracted |
| Validator run on test sprites | PASS (see below) |
| Comparison boards built for both resolutions | PASS (test images only, not for approval) |

Test files and outputs are in the scratchpad, not in the project, because they are test fixtures.

## Folders

| Path | Purpose |
|---|---|
| `art_source/` | LibreSprite source files (`.aseprite` / `.ase`), owner or artist drawings |
| `assets/comparison/480x270/` | Approved PNG exports for the 480×270 test |
| `assets/comparison/640x360/` | Approved PNG exports for the 640×360 test |
| `docs/art/validation/` | Validator reports and previews |
| `docs/art/comparison/` | Side-by-side boards |

The rejected prototype stays in `assets/prototype/`, `scenes/prototype/` and `docs/prototype/`, for comparison only.

## LibreSprite commands

Export a source file to PNG at native size (run from the project root):

```powershell
& "C:\Users\lukas\Tools\LibreSprite-1.3\libresprite.exe" -b "art_source\conifer.aseprite" --save-as "assets\comparison\480x270\conifer.png"
```

Export at 4× with nearest-neighbour, for review only (never for Godot):

```powershell
& "C:\Users\lukas\Tools\LibreSprite-1.3\libresprite.exe" -b "art_source\conifer.aseprite" --scale 4 --save-as "docs\art\validation\conifer_x4.png"
```

## Validation and comparison

```powershell
tools\sprite-gen\.venv\Scripts\python.exe tools\art\validate_sprite.py assets\comparison\480x270\conifer.png --expect-size 24x40
tools\sprite-gen\.venv\Scripts\python.exe tools\art\compare_resolutions.py --sprites assets\comparison\480x270 --out-dir docs\art\comparison
```

Use the same three sprite files for both resolutions. The comparison script puts them in identical layouts on each canvas. Art for the 640×360 test has to be drawn at its own target size (the explorer at 40–48 px) for it to be a real test. **Scaling the 480 art up to 640 is not allowed**, because a non-integer multiplier breaks pixel density.

## Validator findings on the rejected sprites (diagnosis only)

Run on the rejected prototype sprites to show what the checks catch. These are not candidates.

| File | Size | Distinct colours | Verdict | Why it matters |
|---|---|---|---|---|
| Conifer (rejected) | 24×40 | 7 | PASS (structure) | Only 7 colours: too flat for a detailed conifer |
| Arch (rejected) | 72×64 | 6 | PASS (structure) | Only 6 colours: no material variation |
| Explorer sheet (rejected) | 48×96 | 14 | REVIEW | Size check fails on purpose: this is a sheet, not a single frame |

The structural checks pass, but colour count is a quality signal, not a pass mark. The rejected art uses far too few colours.

## What must be corrected manually (for any hand-drawn art)

The validator can confirm structure. It cannot judge the art. An artist or the owner must still check:

- Silhouette readability at native size.
- Shading and material: snow on branches, stone blocks and weathering, cloth folds and anatomy.
- Palette: enough hue and value variation to look like real pixel art (typically 16–32 colours per sprite, shared palette across the set).
- Consistent pixel density: no sprite drawn at a different scale than its neighbours.
- Alignment: the explorer's feet on the same base line as the trees and arch.

## Known limits

- Sprite Gen's paid generation was not used, by owner request.
- LibreSprite does not generate artwork.
- The 480×270 and 640×360 explorer targets (32–40 and 40–48 px) have not been drawn yet, so no real comparison can be judged until art for each size exists.
