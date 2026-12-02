class_name Player
extends CharacterBody2D
## Playable developer avatar with fixed-timestep movement and unified Desktop + Android input.

signal health_changed(current: float, maximum: float)

@export var base_speed: float = 145.0
@export var max_health: float = 100.0
@export var arena_half_size: Vector2 = Vector2(944.0, 944.0)

var health: float = 100.0
var speed_multiplier: float = 1.0
var facing_direction: Vector2 = Vector2.RIGHT
var touch_input: Vector2 = Vector2.ZERO


func _ready() -> void:
	health = max_health
	health_changed.emit(health, max_health)


func _physics_process(_delta: float) -> void:
	var input_vec: Vector2 = _read_move_input()
	if input_vec.length_squared() > 0.001:
		facing_direction = input_vec.normalized()
		queue_redraw()
	velocity = input_vec * (base_speed * speed_multiplier)
	move_and_slide()
	global_position = Vector2(
		clampf(global_position.x, -arena_half_size.x, arena_half_size.x),
		clampf(global_position.y, -arena_half_size.y, arena_half_size.y)
	)


func _read_move_input() -> Vector2:
	if touch_input.length_squared() > 0.001:
		return touch_input.limit_length(1.0)
	var axis: Vector2 = Input.get_vector("move_left", "move_right", "move_up", "move_down")
	return axis.limit_length(1.0)


func _draw() -> void:
	# Crisp 32x32 Neon Pixel placeholder sprite (replaced in Phase 2 pixel art pass)
	var body_rect := Rect2(-12.0, -12.0, 24.0, 24.0)
	draw_rect(Rect2(-14.0, -14.0, 28.0, 28.0), Color("#0b0e14"), true)
	draw_rect(body_rect, Color("#00e5ff"), true)
	draw_rect(Rect2(-8.0, -8.0, 16.0, 8.0), Color("#12161c"), true)

	# Facing indicator visor dot
	var visor_offset: Vector2 = facing_direction * 4.0
	draw_rect(Rect2(visor_offset.x - 2.0, -6.0, 4.0, 4.0), Color("#39ff14"), true)

	# Overhead health bar
	var bar_width: float = 28.0
	var bar_height: float = 4.0
	var bar_pos := Vector2(-bar_width * 0.5, -22.0)
	draw_rect(Rect2(bar_pos, Vector2(bar_width, bar_height)), Color("#2b2b2b"), true)
	var ratio: float = clampf(health / max_health, 0.0, 1.0)
	var fill_color: Color = Color("#39ff14") if ratio > 0.5 else (Color("#ffd700") if ratio > 0.2 else Color("#ff4d4d"))
	draw_rect(Rect2(bar_pos, Vector2(bar_width * ratio, bar_height)), fill_color, true)
