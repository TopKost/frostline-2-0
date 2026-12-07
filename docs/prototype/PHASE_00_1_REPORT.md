# Phase 00.1: Ancient Frozen World visual prototype

Status: **built and verified in the Godot 4.7.2 engine. Awaiting owner approval of the in-game pixel-art style.** No further regions, gameplay systems or production work have been started.

## What was built

- Scene: `scenes/prototype/frostline_prototype.tscn`. It is a separate test scene. The project's `main_scene` is still the neutral startup scene, as the setup freeze requires. To run the prototype, open it in the editor and press F6, or run it with `--scene`.
- Temporary explorer (`scripts/prototype/explorer_prototype.gd`): WASD movement, four-direction facing, a 3-frame walk cycle, and a smooth camera with clamped bounds.
- Environment: snow-covered ground with drifts and ice cracks, a packed-snow path, three distinct conifer variants, three rock sizes, a frozen shrub, two tuft sizes, and a broken stone arch with a faint ice rune.
- Atmosphere: 40 snowflakes, a cool `CanvasModulate` tint, and a subtle vignette.
- Collisions: trunks, rocks and arch pillar bases block movement; invisible world bounds surround the map.

## Visual review

Checked at native 320 × 180 and at 4× nearest-neighbour enlargement (`docs/prototype/screens/*_x4.png`).

Works:
- Palette is coherent and limited. Snow, stone and conifer greens sit well together.
- Outlines are crisp and consistent across trees, rocks, arch and explorer.
- Depth sorting is correct: the explorer passes behind and in front of trees by their base y.
- The arch, path and trees form a readable landscape. The arch reads as a ruin.
- The explorer silhouette (hat, scarf, coat, backpack) is readable at native size and in all four directions.
- Light stays subtle. No bloom or glow.

Known issues, left for owner review rather than hidden:
- **Tufts** still read as small dark marks at 1×. They are legible but weak. A lighter tuft palette would fix it.
- **Arch shadow** is a dithered hatch under the pillars. It reads as a shadow, but it is busy.
- **Explorer walk cycle** has only 2 walk frames. The stride change is small at native size.
- **Snowfall** is barely visible at native size. This matches the "subtle" brief, but the owner may want more.
- **Conifers** are stylised with white snow bands. They are clean but simpler than the concept art's snow.
- The approved concept is an atmospheric reference only. This prototype is not a literal match to it.

## Test results

Windowed run of the real project through Godot 4.7.2 (`tests/prototype/prototype_visual_test.gd`). Final run: **14 passed, 0 failed.**

| Check | Result |
|---|---|
| Explorer present | PASS |
| Explorer starts on the path | PASS |
| Idle keeps position | PASS |
| D moves the explorer right | PASS |
| Facing right after D | PASS |
| S faces down | PASS |
| W faces up | PASS |
| Trunk blocks the explorer (x=48.0 < 52.0) | PASS |
| Camera tracks the clamped target | PASS (distance 0.0 px) |
| Five native captures (320 × 180) saved | PASS |

Other checks:
- Headless import (`--headless --import`) completed with no errors.
- Scene load (`--scene ... --quit-after 5`) produced no errors or warnings.
- Movement and collision were verified in the real engine, not by reading the code.

Not checked:
- **GodotMCP tools were not available in this session.** The project's `.mcp.json` lists a `godot` server, and `claude mcp list` reports it as connected. This Claude session started in the Vicaso folder, so the project-scoped server was not attached. I drove the same Godot 4.7.2 executable directly for all runs and captures. To use GodotMCP tools, start Claude Code from the FROSTLINE project folder.
- Snowfall and vignette were checked visually only, not by a numeric test.
- No gameplay beyond the movement and collision checks listed above.

## Files

Created:
- `tools/pixel_art/generate_prototype.py`: deterministic sprite, ground and scene generator
- `tools/pixel_art/enlarge_captures.py`: 4× capture enlargements
- `assets/prototype/*.png`: 14 source PNGs (explorer_sheet, arch_ruin, ground_snowfield, pine_a/b/c, rock_a/b/c, tuft_a/b, shrub_a, snowflake, vignette)
- `scenes/prototype/frostline_prototype.tscn`: prototype scene
- `scripts/prototype/explorer_prototype.gd`: explorer movement and animation
- `tests/prototype/prototype_visual_test.gd`: windowed runtime test and capture
- `docs/prototype/PALETTE_AND_SCALE.md`: palette and pixel-scale documentation
- `docs/prototype/PHASE_00_1_REPORT.md`: this report
- `docs/prototype/sprite_contact_sheet.png`
- `docs/prototype/previews/*_x4.png`: 4× sprite previews
- `docs/prototype/screens/*.png` and `*_x4.png`: five in-engine captures and their enlargements

Modified:
- `project.godot`: viewport changed from 640 × 360 to 320 × 180; `[input]` section added with WASD actions (`move_left`, `move_right`, `move_up`, `move_down`). Main scene, renderer and editor plugin settings are unchanged.

Not modified:
- The Vicaso project and `C:\Users\lukas\my-game` were not touched.
- No other FROSTLINE project was created.
- No paid generation, external service or Sprite Gen generation was used.
