class_name Enemy
extends Node2D
## Data-driven enemy with animated 32x32/48x48 Neon Pixel Art sprites and archetype behaviors.

const KNOCKBACK_DECAY: float = 9.0
const HIT_FLASH_DURATION: float = 0.09
const ANIM_FPS: float = 7.5

var enemy_id: String = "standard"
var label: String = "BUG"
var base_color: Color = Color("#ff4d4d")
var size_px: float = 24.0
var art_scale: float = 0.0
var radius: float = 12.0
var max_health: float = 20.0
var health: float = 20.0
var move_speed: float = 58.0
var contact_damage: float = 16.0
var xp_multiplier: float = 1.0
var knockback_immune: bool = false
var jitter_strength: float = 0.0

var split_timeout: float = 0.0
var split_timer: float = 0.0
var splits_into: String = ""
var split_count: int = 0
var has_split: bool = false

var overflow_thresholds: Array = []
var overflow_spawn_id: String = ""
var overflow_count: int = 0

var aura_radius: float = 0.0
var aura_speed_mult: float = 1.0
var speed_boost_mult: float = 1.0

var knockback_vel: Vector2 = Vector2.ZERO
var _hit_flash_timer: float = 0.0
var _anim_time: float = 0.0
var _last_frame: int = 0
var _facing_left: bool = false
var _light_dir: Vector2 = Vector2(0.4, 0.25)
var _sprite_sheet: Texture2D = null
var _emissive_sheet: Texture2D = null
var _emissive_node: Node2D = null
var _last_draw_src: Rect2 = Rect2()
var _last_draw_dst: Rect2 = Rect2()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_emissive_node = Node2D.new()
	_emissive_node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var unshaded := CanvasItemMaterial.new()
	unshaded.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	_emissive_node.material = unshaded
	_emissive_node.draw.connect(_draw_emissive)
	add_child(_emissive_node)


func setup(
	type_id: String,
	stats: Dictionary,
	spawn_pos: Vector2,
	hp_mult: float = 1.0,
	dmg_mult: float = 1.0,
	xp_mult: float = 1.0
) -> void:
	enemy_id = type_id
	global_position = spawn_pos
	label = str(stats.get("label", "BUG"))
	base_color = Color(str(stats.get("color", "#ff4d4d")))
	size_px = float(stats.get("size_px", 24.0))
	art_scale = float(stats.get("art_scale", 0.0))
	radius = size_px * 0.5
	max_health = float(stats.get("base_health", 20.0)) * hp_mult
	health = max_health
	move_speed = float(stats.get("speed", 58.0))
	contact_damage = float(stats.get("damage", 16.0)) * dmg_mult
	xp_multiplier = float(stats.get("xp_multiplier", 1.0)) * xp_mult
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
	aura_radius = float(stats.get("aura_radius", 0.0))
	aura_speed_mult = float(stats.get("aura_speed_mult", 1.0))
	speed_boost_mult = 1.0
	knockback_vel = Vector2.ZERO
	_hit_flash_timer = 0.0
	_anim_time = randf() * 4.0
	_facing_left = false
	var sheet_path: String = SpriteCache.get_enemy_sheet_path(type_id)
	_sprite_sheet = SpriteCache.get_lit_tex(sheet_path)
	_emissive_sheet = SpriteCache.get_emissive_tex(sheet_path)
	material = SpriteCache.get_multilayer_material(sheet_path, 0.72, true)
	var fcount: int = _get_frame_count()
	_last_frame = int(_anim_time) % fcount
	queue_redraw()
	if _emissive_node != null:
		_emissive_node.queue_redraw()


func _get_frame_count() -> int:
	if _sprite_sheet == null:
		return 1
	var fh: float = maxf(1.0, float(_sprite_sheet.get_height()))
	return maxi(1, int(round(float(_sprite_sheet.get_width()) / fh)))


func step_movement(delta: float, target_pos: Vector2, separation: Vector2) -> bool:
	## Moves enemy toward player with soft separation; returns true if Scope Creep timed split triggers.
	_anim_time += delta * ANIM_FPS
	var to_target: Vector2 = target_pos - global_position
	var vel: Vector2 = Vector2.ZERO
	if to_target.length_squared() > 0.01:
		var dir_to_player: Vector2 = to_target.normalized()
		_light_dir = -dir_to_player
		vel = dir_to_player * (move_speed * speed_boost_mult)
		if absf(to_target.x) > 4.0:
			var next_left: bool = to_target.x < 0.0
			if next_left != _facing_left:
				_facing_left = next_left
				queue_redraw()

	if jitter_strength > 0.0:
		vel += Vector2(randf_range(-1.0, 1.0), randf_range(-1.0, 1.0)) * jitter_strength

	vel += separation + knockback_vel
	global_position += vel * delta
	knockback_vel = knockback_vel.move_toward(Vector2.ZERO, knockback_vel.length() * minf(1.0, KNOCKBACK_DECAY * delta))

	var cur_frame: int = int(_anim_time) % _get_frame_count()
	if cur_frame != _last_frame:
		_last_frame = cur_frame
	queue_redraw()
	if _emissive_node != null:
		_emissive_node.queue_redraw()

	if _hit_flash_timer > 0.0:
		_hit_flash_timer = maxf(0.0, _hit_flash_timer - delta)
		queue_redraw()

	if split_timeout > 0.0 and not has_split:
		split_timer += delta
		if split_timer >= split_timeout:
			return true

	return false


func apply_damage(amount: float, knockback_impulse: Vector2 = Vector2.ZERO) -> Dictionary:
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
	# High-Priority speed aura for Feature Request (REQ)
	if aura_radius > 0.0:
		var pulse: float = 0.5 + 0.5 * sin(_anim_time * 1.4)
		draw_circle(Vector2.ZERO, aura_radius, Color(1.0, 0.18, 0.59, 0.05 + 0.04 * pulse))
		var ring_col := Color(1.0, 0.30, 0.65, 0.35 + 0.25 * pulse)
		var seg_count: int = 16
		var rot: float = _anim_time * 0.22
		for s in range(seg_count):
			var a0: float = rot + (float(s) / float(seg_count)) * TAU
			var a1: float = a0 + (TAU / float(seg_count)) * 0.55
			draw_arc(Vector2.ZERO, aura_radius, a0, a1, 4, ring_col, 1.5)
	elif speed_boost_mult > 1.01:
		draw_arc(Vector2.ZERO, radius + 3.0, 0.0, TAU, 16, Color(1.0, 0.78, 0.15, 0.65), 1.5)

	# Soft feathered elliptical ground shadow fed by dynamic lantern direction
	var bob_wave: float = absf(sin(_anim_time * 1.4))
	var shadow_scale: float = 1.0 - 0.12 * bob_wave
	var sh_off := Vector2(_light_dir.x * 4.0, _light_dir.y * 2.0)
	var shadow_tex: Texture2D = SpriteCache.get_shadow_tex()
	if shadow_tex != null:
		var sw: float = maxf(size_px * 1.16, 18.0) * shadow_scale
		var sh: float = sw * 0.44
		draw_texture_rect(
			shadow_tex,
			Rect2(-sw * 0.5 + sh_off.x, radius * 0.65 - sh * 0.5 + sh_off.y, sw, sh),
			false,
			Color(1.0, 1.0, 1.0, 0.80)
		)
	else:
		draw_circle(Vector2(sh_off.x, radius * 0.72 + sh_off.y), radius * 0.65, Color(0.0, 0.0, 0.0, 0.32))

	if _sprite_sheet != null:
		var fcount: int = _get_frame_count()
		var fw: float = float(_sprite_sheet.get_width()) / float(fcount)
		var fh: float = float(_sprite_sheet.get_height())
		var src := Rect2(float(_last_frame) * fw, 0.0, fw, fh)
		var tint: Color = Color(2.4, 2.4, 2.4, 1.0) if _hit_flash_timer > 0.0 else Color.WHITE
		var sx: float = -1.0 if _facing_left else 1.0
		if art_scale > 0.0:
			var draw_sz: float = fh * art_scale
			var half: float = draw_sz * 0.5
			var bob_y: float = roundf(-1.0 * bob_wave)
			# Dynamic oblique cast shadow leaning away from the Wizard's lantern
			var skew_x: float = clampf(-_light_dir.x * 0.42, -0.45, 0.45)
			var cast_xform := Transform2D(
				Vector2(sx, 0.0),
				Vector2(skew_x, -0.32),
				Vector2(sh_off.x, radius * 0.62 + sh_off.y)
			)
			draw_set_transform_matrix(cast_xform)
			draw_texture_rect_region(
				_sprite_sheet,
				Rect2(-half, -draw_sz + 3.0, draw_sz, draw_sz),
				src,
				Color(0.02, 0.03, 0.08, 0.30)
			)
			var dst := Rect2(-half, -half + bob_y, draw_sz, draw_sz)
			_last_draw_src = src
			_last_draw_dst = dst
			draw_set_transform(Vector2.ZERO, 0.0, Vector2(sx, 1.0))
			draw_texture_rect_region(_sprite_sheet, dst, src, tint)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		else:
			var pop: float = 1.14 if _hit_flash_timer > 0.0 else 1.0
			var draw_sz: float = maxf(size_px * 1.25, 22.0) * pop
			var half: float = draw_sz * 0.5
			var bob_y: float = -1.2 * bob_wave
			var lean_rot: float = sin(_anim_time * 1.4) * 0.06
			var dst := Rect2(-half, -half + bob_y, draw_sz, draw_sz)
			draw_set_transform(Vector2.ZERO, lean_rot, Vector2(sx, 1.0))
			draw_texture_rect_region(_sprite_sheet, dst, src, tint)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	else:
		var fill_col: Color = Color.WHITE if _hit_flash_timer > 0.0 else base_color
		draw_circle(Vector2.ZERO, radius, fill_col)

	# Compact health bar shown once damaged
	if health < max_health and health > 0.0:
		var bar_w: float = maxf(size_px * 1.05, 18.0)
		var bar_h: float = 3.0
		var bar_pos := Vector2(-bar_w * 0.5, -radius - 8.0)
		draw_rect(Rect2(bar_pos - Vector2(1.0, 1.0), Vector2(bar_w + 2.0, bar_h + 2.0)), Color("#0b0e14"), true)
		draw_rect(Rect2(bar_pos, Vector2(bar_w, bar_h)), Color("#3b0d14"), true)
		var pct: float = clampf(health / max_health, 0.0, 1.0)
		draw_rect(Rect2(bar_pos, Vector2(bar_w * pct, bar_h)), Color("#ff4d4d"), true)


func _draw_emissive() -> void:
	if _emissive_node == null or _emissive_sheet == null or _last_draw_dst.size.x <= 0.0:
		return
	var sx: float = -1.0 if _facing_left else 1.0
	var tint: Color = Color(2.4, 2.4, 2.4, 1.0) if _hit_flash_timer > 0.0 else Color.WHITE
	_emissive_node.draw_set_transform(Vector2.ZERO, 0.0, Vector2(sx, 1.0))
	_emissive_node.draw_texture_rect_region(_emissive_sheet, _last_draw_dst, _last_draw_src, tint)
	_emissive_node.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
