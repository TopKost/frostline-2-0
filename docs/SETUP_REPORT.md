# FROSTLINE 2.0 setup report

Verified on Windows on 7 December 2026.

**Project root** `C:\Users\lukas\Documents\Codex\2026-12-07\frostline-2-0-additional-mandatory-development\outputs\FROSTLINE-2.0`

| Tool | Installed | Configured | Tested | Notes |
|---|---|---|---|---|
| Claude Code Game Studios | Yes | Yes | Yes | v1.3.0 at `abc0de79d6ceb0b5d7aa693945849b3937afbe6a`. Selected roles and two manual workflows. Claude listed the workflows and the Studio helper resolved the Godot configuration. |
| Godogen | Yes | Yes | Yes | `07eaa1d11e82dc15bfdee1fcda994ec09cb6d965`. Claude listed both project skills as user-only. The configured windowed screenshot workflow passed on the neutral scene. |
| Sprite Gen | Yes | Yes | Yes | v4.4.0 at `42a5a497358b1647b2ac6d5b1a80d3dffdcaacf4`. Claude listed the skill. The local CLI unpacked a checker fixture, composed an atlas and previewed its animation. |
| GodotMCP | Yes | Yes | Yes | OREBRON addon v0.1.0 and Windows server built from `20ca9bd083ad752d81fdcd7913cf217712512597`. Claude connected and listed 30 tools. Live tests passed against the same executable and project configuration. |

## Installed paths

Local paths in this table are relative to the project root above. The project still uses the existing Godot and Claude Code installations.

| Component | Path |
|---|---|
| Godot 4.7.2 stable official `ed1daf0bf` | `C:\Users\lukas\Downloads\Godot_v4.7.2-stable_win64.exe\Godot_v4.7.2-stable_win64_console.exe` |
| Claude Code 2.1.335 | `C:\Users\lukas\AppData\Roaming\npm\claude.ps1`. The current Claude login was verified. |
| Git 2.56.1.windows.1 and Git Bash | `C:\Program Files\Git\cmd\git.exe` and `C:\Program Files\Git\bin\bash.exe` |
| Node.js 26.13.1 and Skills CLI 1.10.1 | `C:\Program Files\nodejs\node.exe`. The installer ran with `npx` at project scope. |
| Python | Python 3.15.2 on PATH. The Sprite Gen environment uses CPython 3.14.9, NumPy 2.5.5 and Pillow 13.0.0. |
| Studio configuration, role and workflow files | `project.yaml`, `.claude/agents/{godot-gdscript-specialist,qa-tester}.md`, `.claude/skills/studio-scope-check/`, `.claude/skills/studio-smoke-check/`, `.claude/hooks/yaml-helper.sh`, `.claude/engines/engines.tsv`, `.claude/scripts/engine-row.awk` |
| Godogen installed skills | `.claude/skills/engine-guide/` and `.claude/skills/asset-gen/` |
| Sprite Gen skill and offline CLI | `.claude/skills/sprite-gen/`, `tools/sprite-gen/Invoke-SpriteGen.ps1` and `tools/sprite-gen/.venv/Scripts/sprite-gen.exe` |
| OREBRON project integration | `addons/godot_mcp/`, `tools/godot-mcp/godot-mcp.exe` and local `.mcp.json` |
| Official Claude plugins | `C:\Users\lukas\.claude\plugins\cache\claude-plugins-official\feature-dev\1.0.1`, `…\code-review\1.0.1`, and `…\code-simplifier\1.0.0`. All three are enabled at project scope. |
| Pixel-art editors | Aseprite and LibreSprite were not found on PATH, in checked install locations and registry entries, or in the Steam library. Sprite Gen's verified offline PNG/atlas path is available now. |

Installation references. [Claude Code Game Studios](https://github.com/Donchitos/Claude-Code-Game-Studios) · [Godogen](https://github.com/htdt/godogen) · [Sprite Gen](https://github.com/aldegad/sprite-gen) · [OREBRON GodotMCP](https://github.com/OREBRON/godot-mcp) · [Official Claude plugins](https://github.com/anthropics/claude-plugins-official)

## Claude discovery and conflicts

- Start with `claude --setting-sources project,local` from the project root to use the verified settings without inherited user hooks. Claude's `/memory` showed `./CLAUDE.md` as project instructions. Its SHA-256 stayed `89F07FFE00FFD1D6374B8C284AA024D23E874D76359DF885FA35A91A175C1FCC` through setup.
- `/skills` showed all five project skills as user-only. Studio resolved `Godot`, `4.7.2`, `GDScript`, `scripts/`, `tests/`, collaborative automation, minimal rigor, solo review, and individual team size. Its two roles are read-only and have a six-turn limit. The project uses manual permission mode and asks before the Agent tool is used. Studio browser templates, team commands, and registry hooks are inactive. The YAML helper is a manually run utility.
- The official plugins cover feature planning, code review, and simplification. Debugging and verification use OREBRON diagnostics and the Studio smoke workflow. The active Studio command names are distinct from the official plugins. Godogen gives engine and asset-planning guidance. Sprite Gen handles offline sprite processing.
- The project attaches only OREBRON to Godot and registers it in Claude as the project-scoped `godot` server. The required Codex global Zeegzoog v0.15.0+godot.4.7 addon was enabled when the project was created and verified in a live editor. Its editor was closed and the project copy was replaced by OREBRON at the same addon path. The global setup remains available for other projects. The competing `godot-dev` plugin is disabled in this project's settings because it installs its own server and editor addon. There are no active project hooks.
- The initial Claude trust flow loaded this new project. An inherited external memory import was declined for this project. Claude's `/mcp` panel showed one project server with 30 tools. `claude mcp list` independently reported it connected.
- Claude discovery was tested through the actual CLI with model requests directed to an unused loopback endpoint. No model-driven task or agent was run. Functional Godot tests used a local MCP client against the exact Windows stdio entry in `.mcp.json`.

## Godot checks

| Check | Result |
|---|---|
| Project validation | Headless editor import and a direct startup run completed. The real Godot editor opened the startup scene with the OREBRON addon listening on loopback. |
| Scene and node inspection | `project_info`, `scene_open`, `scene_tree`, and `node_get` returned the live FROSTLINE project and its `Startup` Node2D. |
| Scene and script editing | Created a disposable scene, added a node, set its position, attached a GDScript file and saved the scene. The live property read matched the saved file. |
| GDScript diagnostics | The valid probe parsed. The invalid probe returned a file, line 3, and a parse error from Godot. |
| Launch and runtime errors | The windowed startup scene ran with no captured errors. A separate headless probe emitted a deliberate error that appeared in `game_output` with its raw GDScript backtrace. |
| Real screenshot | `game_screenshot` returned a fresh 640 × 360 PNG from the windowed Godot viewport. [Startup capture](../../FROSTLINE-startup-verification.png) |
| Stop | `game_stop` stopped both runs. Follow-up calls confirmed `running: false`. OREBRON reports a Windows stop exit code of 1 after process termination. |
| Test cleanup | The diagnostic assets were removed from the project. The startup scene's contents stayed identical. |

OREBRON had no GitHub release or tags at setup time. The documented source build path was used with Go 1.27.4. The binary reports `dev` and embeds the commit recorded above. To restore on another Windows checkout, build the pinned source with `go build -trimpath -o <project-root>\tools\godot-mcp\godot-mcp.exe ./cmd/godot-mcp`, then run `pwsh -NoProfile -File tools/godot-mcp/Configure-GodotMcp.ps1 -GodotPath <Godot-console-exe>` from the project root. Open the project in Godot and check `claude mcp list`. The machine-specific config, compiled binary, caches, and virtual environment are Git-ignored.

## Offline asset safeguards

The Sprite Gen test used a geometric PNG grid outside the project. It produced two 8 × 8 RGBA frames with clean binary alpha, a 16 × 8 RGBA atlas and manifest, and a two-frame GIF preview. The wrapper rejected the generation command. The project asset workflow exposes local processing only. No generation credentials, paid providers, automatic fallback, or external generation calls were activated. Godogen's original provider material is reference text. Future chargeable calls require explicit owner approval of the provider, operation, and cost.

See [the asset QC checklist](ASSET_QC.md) for native-resolution output, nearest-neighbor previews, transparent PNGs, atlas mapping, and owner review before integration.

## Git and handoff

The setup uses a local `main` repository with one verified setup checkpoint and no remote. Git had no configured author identity on this machine, so the setup checkpoint uses the project-local placeholder author `FROSTLINE 2.0 Setup <frostline-setup@users.noreply.local>`. The former FROSTLINE project was only inspected. Its `project.godot` SHA-256 matched before and after the setup. The project includes the requested startup scene, project instructions, documentation, reserved Godot folders, and development integrations. The renderer and viewport scale are provisional. See [the Claude handoff](CLAUDE_HANDOFF.md).
