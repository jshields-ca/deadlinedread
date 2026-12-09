class_name ArenaProps
extends Node2D
## Procedural sparse solid biome obstacles and destructible Data Crates with smooth circle push-out.

signal crate_destroyed(pos: Vector2)

const SOLID_COUNT: int = 10
const CRATE_INITIAL_COUNT: int = 10
const CRATE_MAX_COUNT: int = 10
const CRATE_RESPAWN_INTERVAL: float = 34.0
const SOLID_RADIUS: float = 22.0
const CRATE_RADIUS: float = 15.0
const CRATE_MAX_HP: float = 30.0
const SPAWN_CLEAR_RADIUS: float = 220.0
const MIN_SOLID_SPACING: float = 220.0
const MIN_PROP_SPACING: float = 135.0
const ARENA_EDGE_MARGIN: float = 110.0

var _solids: Array[Dictionary] = []
var _crates: Array[Dictionary] = []
var _tex_solid: Texture2D = null
var _tex_crate: Texture2D = null
var _crate_respawn_timer: float = 0.0
var _anim_time: float = 0.0
var _biome_led_color: Color = Color("#38bdf8")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	_tex_crate = SpriteCache.get_prop_tex("crate")


func generate_for_biome(biome_id: String, arena_half_size: Vector2) -> void:
	_tex_solid = SpriteCache.get_prop_tex(biome_id)
	_tex_crate = SpriteCache.get_prop_tex("crate")
	_solids.clear()
	_crates.clear()
	_crate_respawn_timer = 0.0
	_anim_time = 0.0
	_biome_led_color = Color("#38bdf8") if biome_id == "blueprint" else (
		Color("#39ff14") if biome_id == "code" else Color("#00e5ff")
	)

	var bound_x: float = maxf(180.0, arena_half_size.x - ARENA_EDGE_MARGIN)
	var bound_y: float = maxf(180.0, arena_half_size.y - ARENA_EDGE_MARGIN)

	for _i in range(SOLID_COUNT):
		var pos: Vector2 = _find_open_position(bound_x, bound_y, MIN_SOLID_SPACING, Vector2.ZERO)
		if pos != Vector2.INF:
			_solids.append({"pos": pos, "radius": SOLID_RADIUS})

	for _j in range(CRATE_INITIAL_COUNT):
		_spawn_crate(bound_x, bound_y, Vector2.ZERO)

	queue_redraw()


func clear_all() -> void:
	_solids.clear()
	_crates.clear()
	_crate_respawn_timer = 0.0
	queue_redraw()


func step_props(delta: float, player_pos: Vector2, arena_half_size: Vector2) -> void:
	_anim_time += delta
	var dirty: bool = false
	for crate in _crates:
		var flash: float = float(crate["flash"])
		if flash > 0.0:
			crate["flash"] = maxf(0.0, flash - delta)
			dirty = true

	if _crates.size() < CRATE_MAX_COUNT:
		_crate_respawn_timer += delta
		if _crate_respawn_timer >= CRATE_RESPAWN_INTERVAL:
			_crate_respawn_timer = 0.0
			var bound_x: float = maxf(180.0, arena_half_size.x - ARENA_EDGE_MARGIN)
			var bound_y: float = maxf(180.0, arena_half_size.y - ARENA_EDGE_MARGIN)
			if _spawn_crate(bound_x, bound_y, player_pos):
				dirty = true

	if dirty or not _solids.is_empty():
		queue_redraw()


func get_glow_points() -> Array[Dictionary]:
	var pts: Array[Dictionary] = []
	var pulse: float = 0.16 + 0.08 * sin(_anim_time * 3.2)
	for solid in _solids:
		pts.append({
			"pos": solid["pos"] as Vector2,
			"radius": 44.0,
			"color": _biome_led_color,
			"alpha": pulse,
		})
	return pts


func resolve_circle_collision(pos: Vector2, radius: float) -> Vector2:
	## Pushes a moving circle out of solid obstacles and unbroken crates so movement slides smoothly.
	var resolved: Vector2 = pos
	for solid in _solids:
		resolved = _push_out(resolved, radius, solid["pos"] as Vector2, float(solid["radius"]))
	for crate in _crates:
		resolved = _push_out(resolved, radius, crate["pos"] as Vector2, float(crate["radius"]))
	return resolved


func damage_crates_in_radius(center: Vector2, radius: float, amount: float, vfx: VfxManager) -> bool:
	## Damages all crates overlapping the given circle; returns true if at least one crate was hit.
	if _crates.is_empty():
		return false

	var hit_any: bool = false
	var i: int = _crates.size() - 1
	while i >= 0:
		var crate: Dictionary = _crates[i]
		var cpos: Vector2 = crate["pos"] as Vector2
		var total_r: float = radius + float(crate["radius"])
		if center.distance_squared_to(cpos) <= total_r * total_r:
			hit_any = true
			crate["hp"] = float(crate["hp"]) - amount
			crate["flash"] = 0.09
			if vfx != null:
				vfx.add_hit_sparks(cpos, Color("#f59e0b"))
			if float(crate["hp"]) <= 0.0:
				_crates.remove_at(i)
				if vfx != null:
					vfx.add_death_burst(cpos, Color("#fbbf24"))
				crate_destroyed.emit(cpos)
		i -= 1

	if hit_any:
		queue_redraw()
	return hit_any


func _spawn_crate(bound_x: float, bound_y: float, avoid_pos: Vector2) -> bool:
	var pos: Vector2 = _find_open_position(bound_x, bound_y, MIN_PROP_SPACING, avoid_pos)
	if pos == Vector2.INF:
		return false
	_crates.append({
		"pos": pos,
		"radius": CRATE_RADIUS,
		"hp": CRATE_MAX_HP,
		"max_hp": CRATE_MAX_HP,
		"flash": 0.0,
	})
	return true


func _find_open_position(bound_x: float, bound_y: float, min_gap: float, avoid_pos: Vector2) -> Vector2:
	var min_gap_sq: float = min_gap * min_gap
	var clear_sq: float = SPAWN_CLEAR_RADIUS * SPAWN_CLEAR_RADIUS
	for _attempt in range(36):
		var cand := Vector2(randf_range(-bound_x, bound_x), randf_range(-bound_y, bound_y))
		if cand.distance_squared_to(avoid_pos) < clear_sq:
			continue
		var valid: bool = true
		for solid in _solids:
			if cand.distance_squared_to(solid["pos"] as Vector2) < min_gap_sq:
				valid = false
				break
		if not valid:
			continue
		for crate in _crates:
			if cand.distance_squared_to(crate["pos"] as Vector2) < min_gap_sq:
				valid = false
				break
		if valid:
			return cand
	return Vector2.INF


func _push_out(pos: Vector2, radius: float, obs_pos: Vector2, obs_radius: float) -> Vector2:
	var diff: Vector2 = pos - obs_pos
	var min_dist: float = radius + obs_radius
	var dist_sq: float = diff.length_squared()
	if dist_sq < min_dist * min_dist:
		if dist_sq > 0.0001:
			return obs_pos + diff.normalized() * min_dist
		return obs_pos + Vector2(min_dist, 0.0)
	return pos


func _draw() -> void:
	var shadow_tex: Texture2D = SpriteCache.get_shadow_tex()
	var led_blink: float = 0.45 + 0.45 * sin(_anim_time * 4.0)

	# Draw solid biome obstacles (48x48) with directional feathered drop shadow & blinking LED
	for solid in _solids:
		var pos: Vector2 = solid["pos"] as Vector2
		var r: float = float(solid["radius"])
		if shadow_tex != null:
			draw_texture_rect(shadow_tex, Rect2(pos + Vector2(-21.0, 9.0), Vector2(52.0, 20.0)), false, Color(1, 1, 1, 0.9))
		else:
			draw_circle(pos + Vector2(0.0, r * 0.62), r * 0.92, Color(0.0, 0.0, 0.0, 0.36))
		if _tex_solid != null:
			draw_texture_rect(_tex_solid, Rect2(pos - Vector2(24.0, 26.0), Vector2(48.0, 48.0)), false)
			var led_col := Color(_biome_led_color.r, _biome_led_color.g, _biome_led_color.b, led_blink)
			draw_rect(Rect2(pos + Vector2(8.0, -14.0), Vector2(3.0, 3.0)), led_col, true)
		else:
			draw_circle(pos, r, Color("#334155"))

	# Draw destructible Data Crates (32x32) with soft shadow, hit flash and mini HP bar
	for crate in _crates:
		var pos: Vector2 = crate["pos"] as Vector2
		var r: float = float(crate["radius"])
		var flash: float = float(crate["flash"])
		if shadow_tex != null:
			draw_texture_rect(shadow_tex, Rect2(pos + Vector2(-14.0, 7.0), Vector2(34.0, 13.0)), false, Color(1, 1, 1, 0.85))
		else:
			draw_circle(pos + Vector2(0.0, r * 0.65), r * 0.82, Color(0.0, 0.0, 0.0, 0.34))
		var tint: Color = Color(2.3, 2.3, 2.3, 1.0) if flash > 0.0 else Color.WHITE
		if _tex_crate != null:
			draw_texture_rect(_tex_crate, Rect2(pos - Vector2(16.0, 16.0), Vector2(32.0, 32.0)), false, tint)
		else:
			draw_rect(Rect2(pos - Vector2(14.0, 14.0), Vector2(28.0, 28.0)), Color("#d97706"), true)

		var hp: float = float(crate["hp"])
		var max_hp: float = float(crate["max_hp"])
		if hp < max_hp and hp > 0.0:
			var bar_w: float = 24.0
			var bar_pos: Vector2 = pos + Vector2(-bar_w * 0.5, -21.0)
			draw_rect(Rect2(bar_pos, Vector2(bar_w, 3.0)), Color("#2b1908"), true)
			draw_rect(Rect2(bar_pos, Vector2(bar_w * clampf(hp / max_hp, 0.0, 1.0), 3.0)), Color("#fbbf24"), true)
