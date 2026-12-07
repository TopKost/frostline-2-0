# FROSTLINE 2.0

FROSTLINE 2.0 is a fresh, original 2D winter-fantasy exploration game. Aim for a mysterious, atmospheric world that rewards exploration and discovery through environmental storytelling, winter survival, distinctive creatures, progression, and original locations. Ask before reusing anything from the former project.

## Setup freeze

The current scope is environment setup and verification. Development begins only after the owner approves a phase. The neutral startup scene verifies the tools. Do not autonomously create a playable area, gameplay, characters, enemies, quests, levels, or assets. Read `docs/CLAUDE_HANDOFF.md` before proposing work.

## Stack and work habits

- Use Godot 4.7.2, statically typed GDScript where practical, Windows desktop first, English in-game text, Git, and small, maintainable scenes and modules.
- Plan large changes with the owner. Work in small, testable stages, keep the project runnable, use descriptive names, and preserve local Git checkpoints. Keep dependencies small and justify additions.
- Verify in the real Godot engine. Check GDScript syntax and runtime output. Capture an actual in-game screenshot for completed visual changes. Report the checks performed and their results.
- Use the smallest relevant slice of code and docs. Batch related checks. Avoid rerunning unchanged asset work and avoid spawning agents unless the owner explicitly requests a specific role. Never start a team or full-studio workflow by default.
- For source paths and Godot checks, see `docs/ARCHITECTURE.md` and `docs/DEVELOPMENT_RULES.md`. Read `docs/ASSET_QC.md` before handling artwork.

## Visual approval

Stardew Valley, Celeste, Dead Cells, Dave the Diver, and cinematic winter-fantasy references inform quality and readability. Use original artwork. The owner will approve perspective, native pixel size, palette, silhouette, scale, and visual direction. Use actual pixel-art production methods.

Keep proportions, animation, anatomy, palette, and perspective consistent. Avoid arbitrary details, smoothed painting presented as pixel art, generic decoration, excessive glow, and production claims about placeholder art.

Present references or a small in-engine prototype before major visual work or a region. Ask before replacing an approved design. Every generated asset requires owner review before integration.

## Tools and costs

- Use OREBRON GodotMCP for scene, node, script, and runtime verification. Run the workflow from this project root with the correct Godot editor open.
- Studio roles and the Godogen and Sprite Gen skills are available on request. For sprite processing, use the local offline workflow in `docs/ASSET_QC.md`. For visual verification, use a real windowed game capture.
- Ask for explicit approval of the provider, operation, and cost before any paid generation or other chargeable API call. Never set credentials, start generation, or select a fallback provider automatically. Treat commands delegated to another agent or subprocess the same way.

## Owner decisions

Claude is the lead developer. The owner and ChatGPT define visual identity, mechanics, creative direction, and phase approvals. Animal companions, magical winter creatures, rare collectible companions, and possible mounts are future concepts. Design and implementation wait for the owner to request that phase.
