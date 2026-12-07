extends SceneTree
## Captures the isolated 640x360 visual test scene through the real engine.
## Run from the project root:
##   Godot_v4.7.2-stable_win64_console.exe --path . -s res://tests/visual_test/phase002_capture.gd -- <output_dir>
## Writes phase002_native_640x360.png from the SubViewport (native render target, no window scaling).

const SCENE_PATH := "res://scenes/visual_test/phase002_visual_test_640.tscn"

var _frame: int = 0
var _out_dir: String = ""
var _viewport: SubViewport = null


func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	_out_dir = args[0] if args.size() > 0 else ProjectSettings.globalize_path("res://docs/phase002/screens")
	DirAccess.make_dir_recursive_absolute(_out_dir)
	root.add_child((load(SCENE_PATH) as PackedScene).instantiate())


func _process(_delta: float) -> bool:
	_frame += 1
	if _frame == 3:
		_viewport = root.find_child("Viewport640x360", true, false) as SubViewport
		if _viewport == null:
			print("[PHASE002] FAIL viewport not found")
			quit(1)
			return true
		print("[PHASE002] viewport size %s" % str(_viewport.size))
	elif _frame == 12:
		var image := _viewport.get_texture().get_image()
		var ok_size := image.get_width() == 640 and image.get_height() == 360
		var err := image.save_png(_out_dir.path_join("phase002_native_640x360.png"))
		print("[PHASE002] %s native capture %dx%d saved=%s" % ["PASS" if ok_size and err == OK else "FAIL",
			image.get_width(), image.get_height(), str(err == OK)])
		quit(0 if ok_size and err == OK else 1)
		return true
	return false
