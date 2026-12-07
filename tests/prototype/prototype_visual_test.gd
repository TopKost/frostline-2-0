extends SceneTree
## Windowed runtime check and capture for the Phase 00.1 prototype.
##
## Run from the project root with the Godot console executable:
##   Godot_v4.7.2-stable_win64_console.exe --path . -s res://tests/prototype/prototype_visual_test.gd -- <output_dir>
##
## Captures native-resolution frames (320x180 root viewport) and prints PASS/FAIL lines.

const SCENE_PATH := "res://scenes/prototype/frostline_prototype.tscn"
const TREE_NAME := "pine_a_00"
const TREE_TRUNK_X := 54.0
const TREE_BASE_Y := 92.0
const STEP_FRAMES := 240

var _frame: int = 0
var _world: Node2D
var _player: ExplorerPrototype
var _camera: Camera2D
var _out_dir: String
var _results: Array[String] = []
var _start_pos: Vector2
var _after_walk_pos: Vector2
var _passed: int = 0
var _failed: int = 0


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_out_dir = args[0] if args.size() > 0 else ProjectSettings.globalize_path("res://docs/prototype/screens")
	DirAccess.make_dir_recursive_absolute(_out_dir)
	var packed: PackedScene = load(SCENE_PATH)
	root.add_child(packed.instantiate())


func _process(_delta: float) -> bool:
	_frame += 1
	if _frame == 2:
		_player = root.find_child("Explorer", true, false) as ExplorerPrototype
		_camera = _player.get_node("Camera") as Camera2D
		_check("explorer present", _player != null)
		_check("explorer starts on the path", _player.position.distance_to(Vector2(200, 204)) < 1.0)
	elif _frame == 30:
		_save("01_idle_start.png")
		_start_pos = _player.position
		_check("idle keeps position", _player.position.distance_to(_start_pos) < 0.5)
	elif _frame == 31:
		Input.action_press("move_right")
	elif _frame == 90:
		_save("02_walk_right.png")
		_check("D moves the explorer right", _player.position.x > _start_pos.x + 10.0)
		_check("facing right after D", _player.facing_row == ExplorerPrototype.ROW_RIGHT)
		Input.action_release("move_right")
	elif _frame == 100:
		Input.action_press("move_down")
	elif _frame == 150:
		_save("03_walk_down.png")
		_check("S faces down", _player.facing_row == ExplorerPrototype.ROW_DOWN)
		Input.action_release("move_down")
	elif _frame == 160:
		Input.action_press("move_up")
	elif _frame == 200:
		_save("04_walk_up.png")
		_check("W faces up", _player.facing_row == ExplorerPrototype.ROW_UP)
		Input.action_release("move_up")
	elif _frame == 210:
		# Collision: start west of the pine trunk on the same row and hold D into it.
		_player.position = Vector2(30, TREE_BASE_Y)
	elif _frame == 212:
		Input.action_press("move_right")
	elif _frame == 212 + STEP_FRAMES:
		Input.action_release("move_right")
	elif _frame == 212 + STEP_FRAMES + 10:
		var blocked_x := _player.position.x
		_check("trunk blocks the explorer (x=%.1f < %.1f)" % [blocked_x, TREE_TRUNK_X - 2.0],
			blocked_x < TREE_TRUNK_X - 2.0 and blocked_x > 30.0)
		_save("05_collision_trunk.png")
	elif _frame == 212 + STEP_FRAMES + 40:
		# The camera aims 12 px above the feet and is clamped so the view stays inside the world (400x300, 320x180 view).
		var target := _player.global_position + Vector2(0, -12)
		target.x = clampf(target.x, 160.0, 400.0 - 160.0)
		target.y = clampf(target.y, 90.0, 300.0 - 90.0)
		var cam_center := _camera.get_screen_center_position()
		_check("camera tracks the clamped target (distance %.1f px)" % cam_center.distance_to(target),
			cam_center.distance_to(target) < 24.0)
		_after_walk_pos = _player.position
		print("[PROTO_TEST] summary passed=%d failed=%d" % [_passed, _failed])
		print("[PROTO_TEST] captures in %s" % _out_dir)
		quit(0 if _failed == 0 else 1)
		return true
	return false


func _save(file_name: String) -> void:
	var image := root.get_texture().get_image()
	var path := _out_dir.path_join(file_name)
	var err := image.save_png(path)
	_check("capture %s (%dx%d) saved" % [file_name, image.get_width(), image.get_height()], err == OK)


func _check(label: String, ok: bool) -> void:
	if ok:
		_passed += 1
	else:
		_failed += 1
	print("[PROTO_TEST] %s %s" % ["PASS" if ok else "FAIL", label])
