# Development rules

Work in small changes with visible acceptance criteria. Consult the owner before major design, architecture, or visual decisions. Keep Git checkpoints local until the owner authorizes a remote.

Run Godot 4.7.2 headless import after changed resources or GDScript classes. Use GodotMCP `script_check` on changed scripts and verify runtime behavior via `game_run`, `game_output`, and `game_stop`. Use a windowed run and `game_screenshot` for visuals. A successful process exit does not replace checking runtime output.

Keep credentials, generated caches, personal Claude settings, and review scratch work out of Git. Apply the asset QC checklist to approved asset work, and retain native-resolution PNGs and frame metadata needed for deterministic import.

Use focused Claude context and ask before delegation. Studio framework guidance is available through the project Studio skills. Use the official plugins on request for feature planning, review, and simplification.
