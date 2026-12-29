class_name Player
extends CharacterBody2D
## Playable developer avatar with animated 32x32 neon pixel sprite, i-frames, and XP progression.

signal health_changed(current: float, maximum: float)
signal xp_changed(current_xp: float, required_xp: float, current_level: int)
signal leveled_up(new_level: int)
signal damaged(amount: float)
signal died

const BASE_XP_TO_LEVEL: float = 40.0
const INVULN_DURATION: float = 0.35
const ANIM_FPS: float = 8.0
const ESPRESSO_SPEED_BONUS: float = 0.35
const ESPRESSO_DURATION: float = 6.5
const GREEN_TEA_DURATION: float = 8.0
const GREEN_TEA_HEAL_PER_SEC: float = 4.0
const CONSTRUCTION_DURATION: float = 6.0
const SHEET_FRAME: int = 48
const ANIM_ROWS: Dictionary = {
	"idle": Vector2i(0, 6),
	"walk": Vector2i(1, 8),
	"cast": Vector2i(2, 4),
	"hit": Vector2i(3, 2),
}

@export var base_speed: float = 145.0
@export var base_max_health: float = 75.0
@export var arena_half_size: Vector2 = Vector2(1520.0, 1520.0)

var hit_radius: float = 12.0
var max_health: float = 75.0
var health: float = 75.0
var speed_multiplier: float = 1.0
var global_damage_multiplier: float = 1.0
var xp_gain_multiplier: float = 1.0
var pickup_radius_multiplier: float = 1.0
var damage_reduction: float = 0.0
var hp_regen_per_sec: float = 0.0

var level: int = 1
var xp: float = 0.0
var xp_to_next_level: float = BASE_XP_TO_LEVEL
var pending_level_ups: int = 0

var facing_direction: Vector2 = Vector2.RIGHT
var touch_input: Vector2 = Vector2.ZERO
var espresso_timer: float = 0.0
var green_tea_timer: float = 0.0
var construction_timer: float = 0.0
var owned_passives: Dictionary = {}
var _invuln_timer: float = 0.0
var _cast_timer: float = 0.0
var _regen_ui_timer: float = 0.0
var _is_dead: bool = false
var _anim_time: float = 0.0
var _frame_clock: float = 0.0
var _walk_bob_phase: float = 0.0
var _is_moving: bool = false
var _facing_left: bool = false
var _sprite_sheet: Texture2D = null
var _emissive_sheet: Texture2D = null
var _emissive_node: Node2D = null
var _last_src: Rect2 = Rect2(0.0, 0.0, 48.0, 48.0)

@onready var wizard_light: PointLight2D = $WizardLight


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	var wiz_path: String = "res://assets/sprites/player_sheet_v3.png"
	material = SpriteCache.get_multilayer_material(wiz_path, 0.72, true)
	_sprite_sheet = SpriteCache.get_lit_tex(wiz_path)
	_emissive_sheet = SpriteCache.get_emissive_tex(wiz_path)
	_emissive_node = Node2D.new()
	_emissive_node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var unshaded := CanvasItemMaterial.new()
	unshaded.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	_emissive_node.material = unshaded
	_emissive_node.draw.connect(_draw_emissive)
	add_child(_emissive_node)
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
	damage_reduction = 0.0
	hp_regen_per_sec = 0.0
	_regen_ui_timer = 0.0
	level = 1
	xp = 0.0
	xp_to_next_level = BASE_XP_TO_LEVEL
	pending_level_ups = 0
	facing_direction = Vector2.RIGHT
	touch_input = Vector2.ZERO
	espresso_timer = 0.0
	green_tea_timer = 0.0
	construction_timer = 0.0
	owned_passives.clear()
	_invuln_timer = 0.0
	_cast_timer = 0.0
	_is_dead = false
	_anim_time = 0.0
	_frame_clock = 0.0
	_facing_left = false
	health_changed.emit(health, max_health)
	xp_changed.emit(xp, xp_to_next_level, level)
	queue_redraw()


func _physics_process(delta: float) -> void:
	if _is_dead:
		return

	var needs_redraw: bool = false
	if _invuln_timer > 0.0:
		_invuln_timer = maxf(0.0, _invuln_timer - delta)
		needs_redraw = true
	if _cast_timer > 0.0:
		_cast_timer = maxf(0.0, _cast_timer - delta)
		needs_redraw = true
	if espresso_timer > 0.0:
		espresso_timer = maxf(0.0, espresso_timer - delta)
		needs_redraw = true
	if green_tea_timer > 0.0:
		green_tea_timer = maxf(0.0, green_tea_timer - delta)
		needs_redraw = true
	if construction_timer > 0.0:
		construction_timer = maxf(0.0, construction_timer - delta)
		needs_redraw = true
	var total_regen: float = hp_regen_per_sec + (GREEN_TEA_HEAL_PER_SEC if green_tea_timer > 0.0 else 0.0)
	if total_regen > 0.0 and health < max_health:
		health = minf(max_health, health + total_regen * delta)
		_regen_ui_timer += delta
		if _regen_ui_timer >= 0.25 or health >= max_health:
			_regen_ui_timer = 0.0
			health_changed.emit(health, max_health)
		needs_redraw = true

	var input_vec: Vector2 = _read_move_input()
	_is_moving = input_vec.length_squared() > 0.001
	if _is_moving:
		facing_direction = input_vec.normalized()
		if absf(facing_direction.x) > 0.1:
			_facing_left = facing_direction.x < 0.0
		_anim_time += delta * ANIM_FPS
		_walk_bob_phase += delta * 14.0
		needs_redraw = true
	else:
		_anim_time += delta * 3.0
		_walk_bob_phase = 0.0
		needs_redraw = true

	var hit_state: bool = _invuln_timer > INVULN_DURATION - 0.18
	var fps: float = 12.0 if (hit_state or _cast_timer > 0.0) else (11.0 if _is_moving else 6.0)
	_frame_clock += delta * fps

	if wizard_light != null:
		wizard_light.position = Vector2(-12.0 if _facing_left else 12.0, -8.0)
		var pulse: float = 0.08 * sin(_anim_time * 1.8)
		if espresso_timer > 0.0:
			wizard_light.color = Color("#ffd166")
			wizard_light.energy = 0.78 + pulse
			wizard_light.texture_scale = 3.5
		else:
			wizard_light.color = Color(0.45, 0.92, 1.0, 1.0)
			wizard_light.energy = 0.58 + pulse
			wizard_light.texture_scale = 3.0

	var buff_mult: float = (1.0 + ESPRESSO_SPEED_BONUS) if espresso_timer > 0.0 else 1.0
	velocity = input_vec * (base_speed * speed_multiplier * buff_mult)
	move_and_slide()
	global_position = Vector2(
		clampf(global_position.x, -arena_half_size.x, arena_half_size.x),
		clampf(global_position.y, -arena_half_size.y, arena_half_size.y)
	)
	if needs_redraw:
		queue_redraw()
		if _emissive_node != null:
			_emissive_node.queue_redraw()


func take_damage(amount: float) -> void:
	if _is_dead or _invuln_timer > 0.0 or construction_timer > 0.0:
		return
	_invuln_timer = INVULN_DURATION
	var mitigated: float = maxf(1.0, amount * (1.0 - clampf(damage_reduction, 0.0, 0.55)))
	health = maxf(0.0, health - mitigated)
	health_changed.emit(health, max_health)
	damaged.emit(mitigated)
	queue_redraw()
	if health <= 0.0:
		_is_dead = true
		died.emit()


func add_armor_and_regen(reduction_delta: float, regen_delta: float) -> void:
	damage_reduction = minf(0.55, damage_reduction + reduction_delta)
	hp_regen_per_sec += regen_delta


func heal_and_boost_max_health(delta_hp: float) -> void:
	max_health += delta_hp
	health = minf(max_health, health + delta_hp)
	health_changed.emit(health, max_health)
	queue_redraw()


func heal(amount: float) -> void:
	if _is_dead:
		return
	health = minf(max_health, health + amount)
	health_changed.emit(health, max_health)
	queue_redraw()


func apply_espresso_buff() -> void:
	espresso_timer = ESPRESSO_DURATION
	queue_redraw()


func apply_green_tea_buff() -> void:
	green_tea_timer = GREEN_TEA_DURATION
	queue_redraw()


func apply_construction_buff() -> void:
	construction_timer = CONSTRUCTION_DURATION
	queue_redraw()


func trigger_cast_anim() -> void:
	_cast_timer = maxf(_cast_timer, 0.24)


func record_passive(passive_id: String) -> void:
	if passive_id.is_empty():
		return
	owned_passives[passive_id] = int(owned_passives.get(passive_id, 0)) + 1


func has_passive(passive_id: String) -> bool:
	return int(owned_passives.get(passive_id, 0)) > 0


func apply_obstacle_pushout(arena_props: ArenaProps) -> void:
	if arena_props == null:
		return
	var pushed: Vector2 = arena_props.resolve_circle_collision(global_position, hit_radius)
	global_position = Vector2(
		clampf(pushed.x, -arena_half_size.x, arena_half_size.x),
		clampf(pushed.y, -arena_half_size.y, arena_half_size.y)
	)


func gain_xp(amount: float) -> void:
	if _is_dead:
		return
	xp += amount * xp_gain_multiplier
	while xp >= xp_to_next_level:
		xp -= xp_to_next_level
		level += 1
		xp_to_next_level = compute_xp_for_level(level)
		pending_level_ups += 1
	xp_changed.emit(xp, xp_to_next_level, level)
	if pending_level_ups > 0:
		leveled_up.emit(level)


func compute_xp_for_level(target_level: int) -> float:
	## Smooth quadratic+linear curve: fast early upgrades, steady mid/late combat flow.
	var lv_offset: float = float(maxi(0, target_level - 1))
	return BASE_XP_TO_LEVEL + lv_offset * 32.0 + lv_offset * lv_offset * 4.5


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
	var flash_hit: bool = _invuln_timer > 0.0 and int(_invuln_timer * 20.0) % 2 == 0
	var tint: Color = Color(1.0, 0.45, 0.45, 0.9) if flash_hit else Color.WHITE

	var bob_wave: float = absf(sin(_walk_bob_phase)) if _is_moving else 0.0
	var shadow_shrink: float = 1.0 - 0.14 * bob_wave
	var shadow_tex: Texture2D = SpriteCache.get_shadow_tex()
	if shadow_tex != null:
		var sw: float = 32.0 * shadow_shrink
		var sh: float = 13.0 * shadow_shrink
		draw_texture_rect(shadow_tex, Rect2(-sw * 0.5 + 1.5, 15.0 - sh * 0.5, sw, sh), false, Color(1, 1, 1, 0.85))
	else:
		draw_circle(Vector2(0.0, 14.0), 10.0 * shadow_shrink, Color(0.0, 0.0, 0.0, 0.32))

	if espresso_timer > 0.0:
		var pulse_r: float = 18.0 + sin(_anim_time * 3.0) * 2.0
		draw_arc(Vector2.ZERO, pulse_r, 0.0, TAU, 24, Color(1.0, 0.72, 0.12, 0.75), 2.0)
	if green_tea_timer > 0.0:
		var tea_r: float = 22.0 + sin(_anim_time * 2.4) * 2.0
		draw_arc(Vector2.ZERO, tea_r, 0.0, TAU, 24, Color(0.2, 0.9, 0.58, 0.72), 2.0)
	if construction_timer > 0.0:
		var rot: float = _anim_time * 0.65
		for seg in range(8):
			var a0: float = rot + (float(seg) / 8.0) * TAU
			var a1: float = a0 + (TAU / 8.0) * 0.85
			var seg_col := Color("#facc15") if seg % 2 == 0 else Color("#18181b")
			draw_arc(Vector2.ZERO, 31.0, a0, a1, 8, seg_col, 4.0)

	if _sprite_sheet != null:
		var state_key: String = (
			"hit" if _invuln_timer > INVULN_DURATION - 0.18
			else ("cast" if _cast_timer > 0.0 else ("walk" if _is_moving else "idle"))
		)
		var row_info: Vector2i = ANIM_ROWS[state_key] as Vector2i
		var frame_idx: int = int(_frame_clock) % row_info.y
		var fsize: float = float(SHEET_FRAME)
		var src := Rect2(float(frame_idx) * fsize, float(row_info.x) * fsize, fsize, fsize)
		_last_src = src
		var sx: float = -1.0 if _facing_left else 1.0

		# Projected oblique cast shadow matching the animated Web Wizard v3 silhouette
		var cast_xform := Transform2D(Vector2(sx, 0.0), Vector2(-0.26, -0.30), Vector2(2.0, 16.0))
		draw_set_transform_matrix(cast_xform)
		draw_texture_rect_region(
			_sprite_sheet,
			Rect2(-24.0, -44.0, 48.0, 48.0),
			src,
			Color(0.02, 0.03, 0.08, 0.28)
		)

		var dst := Rect2(-24.0, -32.0, 48.0, 48.0)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2(sx, 1.0))
		draw_texture_rect_region(_sprite_sheet, dst, src, tint)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	else:
		draw_rect(Rect2(-12.0, -12.0, 24.0, 24.0), Color("#00e5ff"), true)

	# Overhead health bar
	var bar_width: float = 28.0
	var bar_height: float = 4.0
	var bar_pos := Vector2(-bar_width * 0.5, -28.0)
	draw_rect(Rect2(bar_pos, Vector2(bar_width, bar_height)), Color("#181c20"), true)
	var ratio: float = clampf(health / maxf(1.0, max_health), 0.0, 1.0)
	var fill_color: Color = Color("#39ff14") if ratio > 0.5 else (Color("#ffd700") if ratio > 0.2 else Color("#ff4d4d"))
	draw_rect(Rect2(bar_pos, Vector2(bar_width * ratio, bar_height)), fill_color, true)


func _draw_emissive() -> void:
	if _emissive_node == null or _emissive_sheet == null:
		return
	var sx: float = -1.0 if _facing_left else 1.0
	var dst := Rect2(-24.0, -32.0, 48.0, 48.0)
	_emissive_node.draw_set_transform(Vector2.ZERO, 0.0, Vector2(sx, 1.0))
	_emissive_node.draw_texture_rect_region(_emissive_sheet, dst, _last_src, Color.WHITE)
	_emissive_node.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
