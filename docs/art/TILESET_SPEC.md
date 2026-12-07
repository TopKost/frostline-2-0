# Snow terrain TileSet: specification (Phase 00.4)

Status: **specification only. No terrain artwork exists.** The earlier procedural terrain was rejected and removed. This document says what must be drawn, where it goes in the atlas, and what artwork must be supplied externally.

## Why this spec exists

The available tools cannot produce handcrafted pixel-art snow tiles to the required quality. Pillow and procedural dithering produce the wallpaper look the owner rejected, and resampling the concepts does not give a clean ground. So the work is split: this spec defines the layout, and an artist or the owner supplies the tiles.

## Scale and density

| Item | Value | Reason |
|---|---|---|
| Native resolution | 640 × 360 | Approved |
| Tile size | **16 × 16 px** | Matches the approved sprites: explorer 40×56 (about 3.5 tiles tall), conifer 80×112, arch 128×112 |
| Tile grid | 40 × 22.5 tiles per screen | Keep the screen grid as 16 px |
| Shadow size | 16 × 8 px cells | Half-tile contact shadows |
| Palette | Shared with the approved sprites; 24–32 colours for the whole tileset | Consistent with sprite palettes |
| Filter | Nearest, no mipmaps | Project default |

The sprites are placed with their base point on the tile grid, so each sprite's feet should land on a tile edge or centre.

## Atlas

- File: `assets/tileset_template/snow_tileset_layout_16x16_TEMPLATE_NO_ART.png` (256 × 256, 16 × 16 cells, layout guides only).
- The atlas is 16 columns by 16 rows. Only the slots below are used. Unused slots stay transparent.
- Guides in the template are not art. Remove them from the final atlas.

## Slot map (column, row)

| Row | Cols | Content | Count |
|---|---|---|---|
| 0 | 0–7 | Clean snow base, 8 hand-painted variants with no repeated pattern | 8 |
| 0 | 8–9 | Subtle snow-tone variation (light and mid) | 2 |
| 1 | 0–3 | Raised drift edge: north, east, south, west | 4 |
| 1 | 4–7 | Drift inner and outer corners | 4 |
| 1 | 8–11 | Drift ends (north, east, south, west) | 4 |
| 2 | 0–3 | Packed path: horizontal, vertical, and two curves | 4 |
| 2 | 4–7 | Packed path: four corners | 4 |
| 2 | 8–9 | Path edge transitions into base snow (north, south) | 2 |
| 3 | 0–3 | Footprints (4 variants, not identical) | 4 |
| 3 | 4–5 | Packed footprint trail (straight and turn) | 2 |
| 4 | 0–2 | Small stones, 3 sizes (about 4×3, 6×4, 8×5 px inside the tile) | 3 |
| 4 | 3–4 | Stone pair and stone cluster | 2 |
| 5 | 0–2 | Sparse winter vegetation: dead grass tuft variants | 3 |
| 5 | 3–4 | Frozen shrub, two sizes | 2 |
| 6 | 0–3 | Contact shadow, small (stone, shrub, tuft) | 4 |
| 6 | 4–6 | Contact shadow, medium (sprite base, about 16×8) | 3 |
| 6 | 7 | Contact shadow, large (arch base, 16×8 spread) | 1 |

Rows 7–15 are reserved for the Godot terrain peering set (edge and corner bits) once the art exists.

## Rules for the artwork

- **Clean base:** flat snow tones with restrained variation. No random dots, no dithering pattern across the tile, no speckle noise.
- **Drifts:** raised edges with a clear highlight and a shadow side. They must line up across tile edges.
- **Path:** packed snow with a readable edge. It must not be a bright white arc. Footprints sit on the path.
- **Stones and vegetation:** small, sparse, and grounded with their own shadow. No stick-like shrubs.
- **Shadows:** pixel-consistent, one shade darker than the ground, with no blur.
- **Repetition:** at least 8 base variants, arranged so that no 4×4 block repeats across the screen.
- **Outline:** match the approved sprites (dark 1 px outline on objects, none on flat ground).

## Godot setup (once the artwork exists)

1. Import the final atlas with Nearest filter and no mipmaps.
2. Create a TileSet with tile size 16 × 16 and one TileSetAtlasSource.
3. Assign the slots above. Create a terrain set for base snow and path, with peering bits for drift edges and path transitions.
4. Replace the neutral backdrop in `scenes/visual_test/phase002_visual_test_640.tscn` with a TileMapLayer that uses this TileSet.

## External artwork required

Nothing in this list has been drawn. Each needs an artist or the owner:

1. Base snow tiles (row 0, 8 variants) and subtle variants.
2. Drift edges and corners (rows 1 and 2).
3. Packed path set (row 2).
4. Footprints (row 3).
5. Small stones and clusters (row 4).
6. Sparse vegetation (row 5).
7. Contact shadows (row 6).

Options for getting the art made: an artist working in LibreSprite from the approved sprite palette, or a paid generation service with explicit owner approval of provider and cost.
