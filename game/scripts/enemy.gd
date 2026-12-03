class_name Enemy
extends Node2D
## Data-driven enemy supporting all 6 core developer-nightmare archetypes.

const KNOCKBACK_DECAY: float = 9.0
const HIT_FLASH_DURATION: float = 0.09

var enemy_id: String = "standard"
var label: String = "BUG"
var base_color: Color = Color("#ff4d4d")
var size_px: float = 24.0
var radius: float = 12.0
var max_health: float = 20.0
var health: float = 20.0
var move_speed: float = 58.0
var contact_damage: float = 14.0
var xp_multiplier: float = 1.0
var knockback_immune: bool = false
var jitter_strength: float = 0.0

# Scope Creep Blob splitting state (strictly pause-safe delta timer)
var split_timeout: float = 0.0
var split_timer: float = 0.0
var splits_into: String = ""
var split_count: int = 0
var has_split: bool = false

# Buffer Overflow threshold spawning state
var overflow_thresholds: Array = []
var overflow_spawn_id: String = ""
var overflow_count: int = 0

var knockback_vel: Vector2 = Vector2.ZERO
var _hit_flash_timer: float = 0.0
var _anim_time: float = 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE


func setup(type_id: String, stats: Dictionary, spawn_pos: Vector2) -> void:
	enemy_id = type_id
	global_position = spawn_pos
	label = str(stats.get("label", "BUG"))
	base_color = Color(str(stats.get("color", "#ff4d4d")))
	size_px = float(stats.get("size_px", 24.0))
	radius = size_px * 0.5
	max_health = float(stats.get("base_health", 20.0))
	health = max_health
	move_speed = float(stats.get("speed", 58.0))
	contact_damage = float(stats.get("damage", 14.0))
	xp_multiplier = float(stats.get("xp_multiplier", 1.0))
	knockback_immune = bool(stats.get("knockback_immune", false))
	jitter_strength = float(stats.get("jitter_strength", 0.0))

	split_timeout = float(stats.get("split_timeout_sec", 0.0))
	split_timer = 0.0
	splits_into = str(stats.get("splits_into", ""))
	split_count = int(stats.get("split_count", 0))
	has_split = false

	overflow_thresholds = stats.get("overflow_thresholds", []) as Array
	overflow_spawn_id = str(stats.get("overflow_spawn", ""))
	overflow_count = 0
	knockback_vel = Vector2.ZERO
	_hit_flash_timer = 0.0
	_anim_time = randf() * TAU
	queue_redraw()


func step_movement(delta: float, target_pos: Vector2, separation: Vector2) -> bool:
	## Moves enemy toward player with soft separation; returns true if Scope Creep timed split triggers.
	_anim_time += delta
	var to_target: Vector2 = target_pos - global_position
	var vel: Vector2 = Vector2.ZERO
	if to_target.length_squared() > 0.01:
		vel = to_target.normalized() * move_speed

	if jitter_strength > 0.0:
		vel += Vector2(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * jitter_strength

	vel += separation + knockback_vel
	global_position += vel * delta
	knockback_vel = knockback_vel.move_toward(Vector2.ZERO, knockback_vel.length() * minf(1.0, KNOCKBACK_DECAY * delta))

	if _hit_flash_timer > 0.0:
		_hit_flash_timer = maxf(0.0, _hit_flash_timer - delta)
		queue_redraw()
	elif enemy_id == "buffer_overflow":
		queue_redraw()

	if split_timeout > 0.0 and not has_split:
		split_timer += delta
		if split_timer >= split_timeout:
			return true

	return false


func apply_damage(amount: float, knockback_impulse: Vector2 = Vector2.ZERO) -> Dictionary:
	## Applies damage and returns status flags: killed, should_split, overflow_burst_count.
	health -= amount
	_hit_flash_timer = HIT_FLASH_DURATION
	if not knockback_immune and knockback_impulse.length_squared() > 0.0:
		knockback_vel += knockback_impulse

	var overflow_burst: int = 0
	if enemy_id == "buffer_overflow" and overflow_count < overflow_thresholds.size():
		var hp_ratio: float = health / maxf(1.0, max_health)
		while overflow_count < overflow_thresholds.size() and hp_ratio <= float(overflow_thresholds[overflow_count]):
			overflow_count += 1
			overflow_burst += 2 + overflow_count

	queue_redraw()

	var should_split: bool = false
	var killed: bool = health <= 0.0
	if killed and not splits_into.is_empty() and not has_split:
		should_split = true

	return {
		"killed": killed,
		"should_split": should_split,
		"overflow_burst": overflow_burst,
	}


func _draw() -> void:
	var fill_col: Color = Color.WHITE if _hit_flash_timer > 0.0 else base_color
	var outline_col := Color("#0b0e14")

	# Outer silhouette + neon body
	draw_circle(Vector2.ZERO, radius + 1.5, outline_col)
	draw_circle(Vector2.ZERO, radius, fill_col)
	draw_arc(Vector2.ZERO, radius, 0.0, TAU, 20, base_color.darkened(0.45), 1.5)

	if enemy_id.begins_with("scope_creep"):
		_draw_scope_creep_face()
	elif enemy_id == "buffer_overflow":
		_draw_buffer_overflow_bits()

	# Readable monospace tag
	var font: Font = ThemeDB.fallback_font
	var font_size: int = maxi(8, int(radius * 0.62))
	var text_col: Color = Color("#111111") if _is_light(fill_col) else Color.WHITE
	var text_pos := Vector2(-radius, font_size * 0.35)
	draw_string(font, text_pos, label, HORIZONTAL_ALIGNMENT_CENTER, radius * 2.0, font_size, text_col)

	# Compact health bar shown once damaged
	if health < max_health and health > 0.0:
		var bar_w: float = size_px * 1.05
		var bar_h: float = 3.0
		var bar_pos := Vector2(-bar_w * 0.5, -radius - 6.0)
		draw_rect(Rect2(bar_pos, Vector2(bar_w, bar_h)), Color("#300808"), true)
		var pct: float = clampf(health / max_health, 0.0, 1.0)
		draw_rect(Rect2(bar_pos, Vector2(bar_w * pct, bar_h)), Color("#ff3b3b"), true)


func _draw_scope_creep_face() -> void:
	var eye_r: float = maxf(1.5, radius * 0.14)
	draw_circle(Vector2(-radius * 0.32, -radius * 0.28), eye_r, Color("#181818"))
	draw_circle(Vector2(radius * 0.32, -radius * 0.28), eye_r, Color("#181818"))


func _draw_buffer_overflow_bits() -> void:
	for k in range(3):
		var ang: float = (float(k) * TAU / 3.0) + _anim_time * 3.0
		var bit_pos := Vector2.from_angle(ang) * (radius * 0.72)
		draw_rect(Rect2(bit_pos - Vector2(2.0, 2.0), Vector2(4.0, 4.0)), Color("#ffe600"), true)


func _is_light(col: Color) -> bool:
	return (col.r * 0.299 + col.g * 0.587 + col.b * 0.114) > 0.6
