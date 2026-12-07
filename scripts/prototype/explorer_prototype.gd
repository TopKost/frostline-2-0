class_name ExplorerPrototype
extends CharacterBody2D
## Temporary explorer for the Phase 00.1 visual prototype.
## WASD moves the character, the sprite sheet supplies four-direction facing and a short walk cycle.
## Collisions come from the static decor bodies in the prototype scene.

const MOVE_SPEED: float = 46.0
const WALK_FPS: float = 7.0

const ROW_DOWN: int = 0
const ROW_LEFT: int = 1
const ROW_RIGHT: int = 2
const ROW_UP: int = 3

const SHEET_COLUMNS: int = 3

@onready var _sprite: Sprite2D = $Sprite

var facing_row: int = ROW_DOWN
var _walk_time: float = 0.0


func _physics_process(delta: float) -> void:
	var input_dir: Vector2 = Vector2(
		Input.get_axis("move_left", "move_right"),
		Input.get_axis("move_up", "move_down"))
	if input_dir.length_squared() > 1.0:
		input_dir = input_dir.normalized()

	velocity = input_dir * MOVE_SPEED
	move_and_slide()

	if input_dir == Vector2.ZERO:
		_walk_time = 0.0
		_show_frame(0)
		return

	if absf(input_dir.x) > absf(input_dir.y):
		facing_row = ROW_RIGHT if input_dir.x > 0.0 else ROW_LEFT
	else:
		facing_row = ROW_DOWN if input_dir.y > 0.0 else ROW_UP

	# Walk cycle alternates columns 1 and 2; column 0 is the idle pose.
	_walk_time += delta * WALK_FPS
	_show_frame(1 + (int(_walk_time) % 2))


func _show_frame(column: int) -> void:
	_sprite.frame = facing_row * SHEET_COLUMNS + column
