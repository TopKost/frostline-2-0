---
name: sprite-gen
version: 4.4.0
description: Offline FROSTLINE sprite-sheet extraction, alpha cleanup, frame validation, previews, and atlas composition.
disable-model-invocation: true
---
# Sprite Gen for FROSTLINE

Use the project-local PowerShell entry point in `tools/sprite-gen/Invoke-SpriteGen.ps1`
and the asset QC checks in `docs/ASSET_QC.md`. Work on existing input in an external
scratch directory. Use a fixed native grid, transparent PNGs, a consistent pivot, and
nearest-neighbor preview scaling. Keep the atlas rectangles and frame timings.

The CLI wrapper exposes local processing only. Read [UPSTREAM.md](UPSTREAM.md) and its
linked reference pages for the relevant offline command. Future generation requires an
approved brief, and any paid operation requires explicit approval of the provider,
operation and cost. Never select a fallback or integrate candidate art automatically.
