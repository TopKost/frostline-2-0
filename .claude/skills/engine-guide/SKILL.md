---
name: engine-guide
description: Godogen's Godot guidance adapted for FROSTLINE's Godot 4.7.2, GDScript and 2D verification.
disable-model-invocation: true
---
# Godogen engine guide for FROSTLINE

Use the existing project root, Godot 4.7.2 and typed GDScript for 2D development. Apply
the [GDScript guide](godot-gdscript.md) and the project conventions in
`docs/ARCHITECTURE.md`. [UPSTREAM.md](UPSTREAM.md) retains the source guide index.
Keep the provisional viewport and pixel scale until the owner approves visual direction.

Import changed resources, validate scripts, then use the project's GodotMCP windowed
run, runtime diagnostics, in-game screenshot and stop workflow. Check the image at
its native scale and compare it with the requested acceptance criteria. Use only the
neutral startup scene and disposable diagnostic fixtures during environment setup.
