# Architecture

- `scenes/core/` contains the startup verification scene. Future world, character, and UI scenes have their own directories.
- `scripts/` separates core, gameplay, and systems code. Prefer typed GDScript and small scenes with explicit dependencies.
- `assets/` holds approved, engine-ready files by purpose. `resources/` is for shared Godot resources. Keep source art and review candidates outside imported paths.
- `tests/` is reserved for repeatable test cases. The setup scene is an empty `Node2D` on a neutral clear color.
- `tools/` contains local development utilities. `.claude/` holds project-scoped roles, skills, and settings. Godot editor extensions live in `addons/`.

The provisional verification settings are GL Compatibility, a 640 × 360 viewport, a 1280 × 720 window, viewport stretch with integer scale, and nearest-neighbor canvas filtering. Confirm production resolution and scale with the owner before applying them to artwork or gameplay.
