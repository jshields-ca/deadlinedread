class_name Player
extends CharacterBody2D
## Playable developer avatar with fixed-timestep movement, i-frames, and XP progression.

signal health_changed(current: float, maximum: float)
signal xp_changed(current_xp: float, required_xp: float, current_level: int)
signal leveled_up(new_level: int)
signal died

const BASE_XP_TO_LEVEL: float = 90.0
const XP_LEVEL_GROWTH: float = 1.18
const INVULN_DURATION: float = 0.45

@export var base_speed: float = 145.0
@export var base_max_health: float = 100.0
@export var arena_half_size: Vector2 = Vector2(944.0, 944.0)

var hit_radius: float = 12.0
var max_health: float = 100.0
var health: float = 100.0
var speed_multiplier: float = 1.0
var global_damage_multiplier: float = 1.0
var xp_gain_multiplier: float = 1.0
var pickup_radius_multiplier: float = 1.0

var level: int = 1
var xp: float = 0.0
var xp_to_next_level: float = BASE_XP_TO_LEVEL
var pending_level_ups: int = 0

var facing_direction: Vector2 = Vector2.RIGHT
var touch_input: Vector2 = Vector2.ZERO
var _invuln_timer: float = 0.0
var _is_dead: bool = false


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	reset_for_run()


func reset_for_run() -> void:
	global_position = Vector2.ZERO
	velocity = Vector2.ZERO
	max_health = base_max_health
	health = max_health
	speed_multiplier = 1.0
	global_damage_multiplier = 1.0
	xp_gain_multiplier = 1.0
	pickup_radius_multiplier = 1.0
	level = 1
	xp = 0.0
	xp_to_next_level = BASE_XP_TO_LEVEL
	pending_level_ups = 0
	facing_direction = Vector2.RIGHT
	touch_input = Vector2.ZERO
	_invuln_timer = 0.0
	_is_dead = false
	health_changed.emit(health, max_health)
	xp_changed.emit(xp, xp_to_next_level, level)
	queue_redraw()


func _physics_process(delta: float) -> void:
	if _is_dead:
		return

	if _invuln_timer > 0.0:
		_invuln_timer = maxf(0.0, _invuln_timer - delta)
		queue_redraw()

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


func take_damage(amount: float) -> void:
	if _is_dead or _invuln_timer > 0.0:
		return
	_invuln_timer = INVULN_DURATION
	health = maxf(0.0, health - amount)
	health_changed.emit(health, max_health)
	queue_redraw()
	if health <= 0.0:
		_is_dead = true
		died.emit()


func heal_and_boost_max_health(delta_hp: float) -> void:
	max_health += delta_hp
	health = minf(max_health, health + delta_hp)
	health_changed.emit(health, max_health)
	queue_redraw()


func gain_xp(amount: float) -> void:
	if _is_dead:
		return
	xp += amount * xp_gain_multiplier
	while xp >= xp_to_next_level:
		xp -= xp_to_next_level
		level += 1
		xp_to_next_level = floor(xp_to_next_level * XP_LEVEL_GROWTH)
		pending_level_ups += 1
	xp_changed.emit(xp, xp_to_next_level, level)
	if pending_level_ups > 0:
		leveled_up.emit(level)


func consume_pending_level_up() -> bool:
	if pending_level_ups <= 0:
		return false
	pending_level_ups -= 1
	return pending_level_ups > 0


func _read_move_input() -> Vector2:
	if touch_input.length_squared() > 0.001:
		return touch_input.limit_length(1.0)
	var axis: Vector2 = Input.get_vector("move_left", "move_right", "move_up", "move_down")
	return axis.limit_length(1.0)


func _draw() -> void:
	# Blink lightly during post-hit invulnerability frames
	var flash_hit: bool = _invuln_timer > 0.0 and int(_invuln_timer * 20.0) % 2 == 0
	var body_color: Color = Color("#ff8888") if flash_hit else Color("#00e5ff")

	draw_rect(Rect2(-14.0, -14.0, 28.0, 28.0), Color("#0b0e14"), true)
	draw_rect(Rect2(-12.0, -12.0, 24.0, 24.0), body_color, true)
	draw_rect(Rect2(-8.0, -8.0, 16.0, 8.0), Color("#12161c"), true)

	# Facing indicator visor dot
	var visor_offset: Vector2 = facing_direction * 4.0
	draw_rect(Rect2(visor_offset.x - 2.0, -6.0, 4.0, 4.0), Color("#39ff14"), true)

	# Overhead health bar
	var bar_width: float = 28.0
	var bar_height: float = 4.0
	var bar_pos := Vector2(-bar_width * 0.5, -22.0)
	draw_rect(Rect2(bar_pos, Vector2(bar_width, bar_height)), Color("#2b2b2b"), true)
	var ratio: float = clampf(health / maxf(1.0, max_health), 0.0, 1.0)
	var fill_color: Color = Color("#39ff14") if ratio > 0.5 else (Color("#ffd700") if ratio > 0.2 else Color("#ff4d4d"))
	draw_rect(Rect2(bar_pos, Vector2(bar_width * ratio, bar_height)), fill_color, true)
