---
name: studio-smoke-check
description: Run the manual Claude Code Game Studios smoke gate against the FROSTLINE Godot project.
disable-model-invocation: true
---

# FROSTLINE studio smoke check

FROSTLINE adaptation of Claude Code Game Studios' `smoke-check` workflow. Run only on owner request. Keep the scope to the requested scene and changed behaviors. Work in the main session.

1. Read the relevant acceptance criteria. Confirm through `project_info` that this is the FROSTLINE editor and Godot 4.7.2.
2. Use `script_check` for changed GDScript. Where assets or class names changed, run the engine import check documented in `docs/DEVELOPMENT_RULES.md`.
3. Use `game_run`, then `game_output` to check engine diagnostics. Use a windowed run and `game_screenshot` for visual checks. Use `game_stop` on both success and failure.
4. Report pass, fail, or unverified for each criterion with the actual evidence. Keep reports short. During setup, test only the neutral startup scene and disposable diagnostic fixtures.
