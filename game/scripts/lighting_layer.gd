class_name LightingLayer
extends Node2D
## Batched additive neon glow renderer + drifting dial-up starlight/data motes (gl_compatibility-safe).

const MOTE_COUNT: int = 42
const MOTE_FIELD_RADIUS: float = 540.0
const MAX_DYNAMIC_LIGHTS: int = 6
const DYNAMIC_LIGHT_RANGE: float = 520.0

var _tex_light: Texture2D = null
var _glows: Array[Dictionary] = []
var _motes: Array[Dictionary] = []
var _dyn_lights: Array[PointLight2D] = []
var _anim_time: float = 0.0
var _flash_alpha: float = 0.0
var _crt_enabled: bool = true


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	var mat := CanvasItemMaterial.new()
	mat.blend_mode = CanvasItemMaterial.BLEND_MODE_ADD
	mat.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	material = mat
	_tex_light = SpriteCache.get_tex("res://assets/sprites/light_radial.png")
	for _i in range(MAX_DYNAMIC_LIGHTS):
		var pl := PointLight2D.new()
		pl.texture = _tex_light
		pl.height = 20.0
		pl.enabled = false
		add_child(pl)
		_dyn_lights.append(pl)
	_init_motes(Vector2.ZERO)


func reset(center: Vector2 = Vector2.ZERO, atmosphere_rect: ColorRect = null) -> void:
	_glows.clear()
	_motes.clear()
	_flash_alpha = 0.0
	for pl in _dyn_lights:
		pl.enabled = false
	_init_motes(center)
	_apply_atmosphere(atmosphere_rect, false)
	queue_redraw()


func set_crt_enabled(enabled: bool, atmosphere_rect: ColorRect) -> void:
	_crt_enabled = enabled
	_apply_atmosphere(atmosphere_rect, false)


func trigger_screen_flash(atmosphere_rect: ColorRect, color: Color, strength: float = 0.45) -> void:
	_flash_alpha = clampf(strength, 0.0, 0.85)
	if atmosphere_rect != null and atmosphere_rect.material is ShaderMaterial:
		var sm: ShaderMaterial = atmosphere_rect.material as ShaderMaterial
		sm.set_shader_parameter("flash_rgb", Vector3(color.r, color.g, color.b))
		sm.set_shader_parameter("flash_alpha", _flash_alpha)


func update_atmosphere(delta: float, atmosphere_rect: ColorRect, has_boss: bool) -> void:
	if _flash_alpha > 0.0:
		_flash_alpha = maxf(0.0, _flash_alpha - delta * 2.2)
	_apply_atmosphere(atmosphere_rect, has_boss)


func _apply_atmosphere(atmosphere_rect: ColorRect, has_boss: bool) -> void:
	if atmosphere_rect == null or not (atmosphere_rect.material is ShaderMaterial):
		return
	var sm: ShaderMaterial = atmosphere_rect.material as ShaderMaterial
	sm.set_shader_parameter("crt_strength", 0.16 if _crt_enabled else 0.0)
	sm.set_shader_parameter("vignette_strength", 0.34 if _crt_enabled else 0.18)
	sm.set_shader_parameter("flash_alpha", _flash_alpha)
	var alert_a: float = (0.14 + 0.08 * sin(_anim_time * 4.5)) if has_boss else 0.0
	sm.set_shader_parameter("alert_color", Color(1.0, 0.14, 0.28, alert_a))


func step_lighting(
	delta: float,
	player: Player,
	weapon_system: WeaponSystem,
	pickup_manager: PickupManager,
	boss_manager: BossManager,
	enemy_manager: EnemyManager,
	arena_props: ArenaProps = null
) -> void:
	_anim_time += delta
	_step_motes(delta, player.global_position)
	_glows.clear()

	# Wizard staff lantern bloom + active powerup aura tint
	var wizard_col := Color("#48f5ff")
	var wizard_rad: float = 96.0
	var wizard_alpha: float = 0.16
	if player.construction_timer > 0.0:
		wizard_col = Color("#facc15")
		wizard_rad = 136.0
		wizard_alpha = 0.28
	elif player.green_tea_timer > 0.0:
		wizard_col = Color("#34d399")
		wizard_rad = 120.0
		wizard_alpha = 0.24
	elif player.espresso_timer > 0.0:
		wizard_col = Color("#fbbf24")
		wizard_rad = 128.0
		wizard_alpha = 0.24
	_glows.append({"pos": player.global_position, "radius": wizard_rad, "color": wizard_col, "alpha": wizard_alpha})

	for g in weapon_system.get_glow_points():
		_glows.append(g)
	for g in pickup_manager.get_glow_points():
		_glows.append(g)
	for g in boss_manager.get_glow_points():
		_glows.append(g)
	if arena_props != null:
		for g in arena_props.get_glow_points():
			_glows.append(g)

	for enemy in enemy_manager.enemies:
		if is_instance_valid(enemy) and enemy.aura_radius > 0.0:
			_glows.append({
				"pos": enemy.global_position,
				"radius": 52.0,
				"color": Color("#ff2e97"),
				"alpha": 0.28,
			})

	_update_dynamic_lights(player.global_position)
	queue_redraw()


func _update_dynamic_lights(center: Vector2) -> void:
	var max_dist_sq: float = DYNAMIC_LIGHT_RANGE * DYNAMIC_LIGHT_RANGE
	var candidates: Array[Dictionary] = []
	for i in range(1, _glows.size()):
		var g: Dictionary = _glows[i]
		var gpos: Vector2 = g["pos"] as Vector2
		if center.distance_squared_to(gpos) <= max_dist_sq:
			var score: float = float(g["alpha"]) * float(g["radius"])
			candidates.append({"glow": g, "score": score})
	candidates.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return float(a["score"]) > float(b["score"]))
	var active_count: int = mini(_dyn_lights.size(), candidates.size())
	for idx in range(_dyn_lights.size()):
		var pl: PointLight2D = _dyn_lights[idx]
		if idx < active_count:
			var g: Dictionary = candidates[idx]["glow"] as Dictionary
			pl.enabled = true
			pl.global_position = g["pos"] as Vector2
			pl.color = g["color"] as Color
			pl.energy = clampf(float(g["alpha"]) * 1.6, 0.2, 0.9)
			pl.texture_scale = float(g["radius"]) / 64.0
		else:
			pl.enabled = false


func _init_motes(center: Vector2) -> void:
	var palette: Array[Color] = [Color("#48f5ff"), Color("#39ff14"), Color("#ffe600"), Color("#c084fc")]
	for i in range(MOTE_COUNT):
		var offset := Vector2(
			randf_range(-MOTE_FIELD_RADIUS, MOTE_FIELD_RADIUS),
			randf_range(-MOTE_FIELD_RADIUS, MOTE_FIELD_RADIUS)
		)
		_motes.append({
			"pos": center + offset,
			"vel": Vector2(randf_range(-10.0, 10.0), randf_range(-20.0, -7.0)),
			"size": randf_range(1.5, 3.0),
			"phase": randf() * TAU,
			"color": palette[i % palette.size()],
		})


func _step_motes(delta: float, center: Vector2) -> void:
	for mote in _motes:
		var pos: Vector2 = (mote["pos"] as Vector2) + (mote["vel"] as Vector2) * delta
		if pos.x < center.x - MOTE_FIELD_RADIUS:
			pos.x += MOTE_FIELD_RADIUS * 2.0
		elif pos.x > center.x + MOTE_FIELD_RADIUS:
			pos.x -= MOTE_FIELD_RADIUS * 2.0
		if pos.y < center.y - MOTE_FIELD_RADIUS:
			pos.y += MOTE_FIELD_RADIUS * 2.0
		elif pos.y > center.y + MOTE_FIELD_RADIUS:
			pos.y -= MOTE_FIELD_RADIUS * 2.0
		mote["pos"] = pos


func _draw() -> void:
	# Ambient starlight & dial-up data motes
	for mote in _motes:
		var mpos: Vector2 = mote["pos"] as Vector2
		var col: Color = mote["color"] as Color
		var flicker: float = 0.35 + 0.35 * sin(_anim_time * 3.0 + float(mote["phase"]))
		var sz: float = float(mote["size"])
		draw_rect(Rect2(mpos - Vector2(sz, sz) * 0.5, Vector2(sz, sz)), Color(col.r, col.g, col.b, flicker), true)

	if _tex_light == null:
		return

	# Additive neon glow blooms (boosted when Retro CRT Glow is ON)
	var crt_boost: float = 1.28 if _crt_enabled else 1.0
	for g in _glows:
		var pos: Vector2 = g["pos"] as Vector2
		var r: float = float(g["radius"])
		var col: Color = g["color"] as Color
		var tint := Color(col.r, col.g, col.b, minf(1.0, float(g["alpha"]) * crt_boost))
		draw_texture_rect(_tex_light, Rect2(pos - Vector2(r, r), Vector2(r * 2.0, r * 2.0)), false, tint)
