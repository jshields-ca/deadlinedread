class_name ArenaProps
extends Node2D
## Procedural sparse solid biome obstacles and destructible 3-stage loot Data Crates with debris physics.

signal crate_destroyed(pos: Vector2)

const SOLID_COUNT: int = 18
const CRATE_INITIAL_COUNT: int = 14
const CRATE_MAX_COUNT: int = 14
const CRATE_RESPAWN_INTERVAL: float = 34.0
const SOLID_RADIUS: float = 22.0
const CRATE_RADIUS: float = 15.0
const CRATE_MAX_HP: float = 30.0
const SPAWN_CLEAR_RADIUS: float = 220.0
const MIN_SOLID_SPACING: float = 260.0
const MIN_PROP_SPACING: float = 145.0
const ARENA_EDGE_MARGIN: float = 120.0

var _solids: Array[Dictionary] = []
var _crates: Array[Dictionary] = []
var _debris: Array[Dictionary] = []
var _tex_solid: Texture2D = null
var _tex_barricade: Texture2D = null
var _tex_console_wide: Texture2D = null
var _tex_hub_round: Texture2D = null
var _tex_crate: Texture2D = null
var _tex_crate_sheet: Texture2D = null
var _crate_respawn_timer: float = 0.0
var _anim_time: float = 0.0
var _biome_led_color: Color = Color("#38bdf8")


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	material = SpriteCache.get_pixel_material(false)
	_tex_crate = SpriteCache.get_prop_tex("crate")
	_tex_crate_sheet = SpriteCache.get_prop_tex("crate_sheet")
	_tex_barricade = SpriteCache.get_prop_tex("barricade")
	_tex_console_wide = SpriteCache.get_prop_tex("console_wide")
	_tex_hub_round = SpriteCache.get_prop_tex("hub_round")


func generate_for_biome(biome_id: String, arena_half_size: Vector2) -> void:
	_tex_solid = SpriteCache.get_prop_tex(biome_id)
	_tex_crate = SpriteCache.get_prop_tex("crate")
	_tex_crate_sheet = SpriteCache.get_prop_tex("crate_sheet")
	_tex_barricade = SpriteCache.get_prop_tex("barricade")
	_tex_console_wide = SpriteCache.get_prop_tex("console_wide")
	_tex_hub_round = SpriteCache.get_prop_tex("hub_round")
	_solids.clear()
	_crates.clear()
	_debris.clear()
	_crate_respawn_timer = 0.0
	_anim_time = 0.0
	_biome_led_color = Color("#38bdf8") if biome_id == "blueprint" else (
		Color("#39ff14") if biome_id == "code" else (
			Color("#ff4fd8") if biome_id == "geocities" else Color("#00e5ff")
		)
	)

	var bound_x: float = maxf(180.0, arena_half_size.x - ARENA_EDGE_MARGIN)
	var bound_y: float = maxf(180.0, arena_half_size.y - ARENA_EDGE_MARGIN)

	for idx in range(SOLID_COUNT):
		var pos: Vector2 = _find_open_position(bound_x, bound_y, MIN_SOLID_SPACING, Vector2.ZERO)
		if pos != Vector2.INF:
			var roll: int = idx % 5
			if roll == 0 or roll == 3:
				_solids.append({
					"pos": pos,
					"radius": SOLID_RADIUS,
					"shape": "tower",
					"variant": 0,
					"colliders": [{"off": Vector2.ZERO, "r": SOLID_RADIUS}],
				})
			elif roll == 1 or roll == 4:
				_solids.append({
					"pos": pos,
					"radius": 24.0,
					"shape": "wide",
					"variant": 0 if (idx % 2 == 0) else 1,
					"colliders": [
						{"off": Vector2(-20.0, 0.0), "r": 18.0},
						{"off": Vector2(20.0, 0.0), "r": 18.0},
					],
				})
			else:
				_solids.append({
					"pos": pos,
					"radius": 16.0,
					"shape": "hub",
					"variant": 0,
					"colliders": [{"off": Vector2.ZERO, "r": 16.0}],
				})

	for _j in range(CRATE_INITIAL_COUNT):
		_spawn_crate(bound_x, bound_y, Vector2.ZERO)

	queue_redraw()


func clear_all() -> void:
	_solids.clear()
	_crates.clear()
	_debris.clear()
	_crate_respawn_timer = 0.0
	queue_redraw()


func step_props(delta: float, player_pos: Vector2, arena_half_size: Vector2) -> void:
	_anim_time += delta
	var dirty: bool = false
	for crate in _crates:
		for key in ["flash", "shake", "squash"]:
			var rem: float = float(crate.get(key, 0.0))
			if rem > 0.0:
				crate[key] = maxf(0.0, rem - delta)
				dirty = true

	var d_idx: int = _debris.size() - 1
	while d_idx >= 0:
		dirty = true
		var sh: Dictionary = _debris[d_idx]
		sh["age"] = float(sh["age"]) + delta
		if float(sh["age"]) >= float(sh["lifetime"]):
			_debris.remove_at(d_idx)
			d_idx -= 1
			continue
		var vel: Vector2 = sh["vel"] as Vector2
		vel.y += 380.0 * delta
		var pos: Vector2 = (sh["pos"] as Vector2) + vel * delta
		var floor_y: float = float(sh["floor_y"])
		if pos.y > floor_y and vel.y > 0.0:
			pos.y = floor_y
			vel.y = -absf(vel.y) * 0.42
			vel.x *= 0.68
		sh["pos"] = pos
		sh["vel"] = vel
		sh["rot"] = float(sh["rot"]) + float(sh["spin"]) * delta
		d_idx -= 1

	if _crates.size() < CRATE_MAX_COUNT:
		_crate_respawn_timer += delta
		if _crate_respawn_timer >= CRATE_RESPAWN_INTERVAL:
			_crate_respawn_timer = 0.0
			var bound_x: float = maxf(180.0, arena_half_size.x - ARENA_EDGE_MARGIN)
			var bound_y: float = maxf(180.0, arena_half_size.y - ARENA_EDGE_MARGIN)
			if _spawn_crate(bound_x, bound_y, player_pos):
				dirty = true

	if dirty or not _solids.is_empty() or not _crates.is_empty():
		queue_redraw()


func find_closest_crate_pos(origin: Vector2, max_range: float = INF) -> Vector2:
	var best := Vector2.INF
	var best_sq: float = max_range * max_range if max_range < INF else INF
	for crate in _crates:
		var pos: Vector2 = crate["pos"] as Vector2
		var d_sq: float = origin.distance_squared_to(pos)
		if d_sq < best_sq:
			best_sq = d_sq
			best = pos
	return best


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
	for crate in _crates:
		var hp_ratio: float = clampf(float(crate["hp"]) / maxf(1.0, float(crate["max_hp"])), 0.0, 1.0)
		var speed_mul: float = 6.5 if hp_ratio <= 0.34 else 3.2
		var cpulse: float = 0.5 + 0.5 * sin(_anim_time * speed_mul + float(crate.get("phase", 0.0)))
		var ccol := Color("#00e5ff") if hp_ratio <= 0.34 else Color("#f59e0b")
		pts.append({
			"pos": crate["pos"] as Vector2,
			"radius": 34.0 + (6.0 if hp_ratio <= 0.34 else 0.0),
			"color": ccol,
			"alpha": 0.18 + 0.14 * cpulse,
		})
	return pts


func resolve_circle_collision(pos: Vector2, radius: float) -> Vector2:
	## Pushes a moving circle out of multi-shape solid obstacles and unbroken crates.
	var resolved: Vector2 = pos
	for solid in _solids:
		var spos: Vector2 = solid["pos"] as Vector2
		for col in (solid["colliders"] as Array):
			var c: Dictionary = col as Dictionary
			resolved = _push_out(resolved, radius, spos + (c["off"] as Vector2), float(c["r"]))
	for crate in _crates:
		resolved = _push_out(resolved, radius, crate["pos"] as Vector2, float(crate["radius"]))
	return resolved


func compute_avoidance(pos: Vector2, radius: float, desired_dir: Vector2, side_seed: int) -> Vector2:
	## Computes tangential wrap-around steering so enemies flow around obstacles instead of sticking.
	if desired_dir.length_squared() < 0.001:
		return Vector2.ZERO
	var steer := Vector2.ZERO
	for solid in _solids:
		var spos: Vector2 = solid["pos"] as Vector2
		for col in (solid["colliders"] as Array):
			var c: Dictionary = col as Dictionary
			steer += _steer_circle(pos, radius, spos + (c["off"] as Vector2), float(c["r"]), desired_dir, side_seed)
	for crate in _crates:
		steer += _steer_circle(
			pos, radius, crate["pos"] as Vector2, float(crate["radius"]), desired_dir, side_seed
		)
	if steer.length() > 170.0:
		return steer.normalized() * 170.0
	return steer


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
			crate["shake"] = 0.16
			crate["squash"] = 0.16
			if vfx != null:
				vfx.add_hit_sparks(cpos, Color("#fbbf24"))
			if float(crate["hp"]) <= 0.0:
				_crates.remove_at(i)
				_spawn_crate_debris(cpos)
				if vfx != null:
					vfx.add_death_burst(cpos, Color("#fbbf24"))
					vfx.add_hit_sparks(cpos, Color("#00e5ff"))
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
		"shake": 0.0,
		"squash": 0.0,
		"phase": randf() * TAU,
	})
	return true


func _spawn_crate_debris(origin: Vector2) -> void:
	var palette: Array[Color] = [
		Color("#f59e0b"),
		Color("#b45309"),
		Color("#fde047"),
		Color("#00e5ff"),
		Color("#475569"),
	]
	for idx in range(7):
		var dir_x: float = randf_range(-130.0, 130.0)
		if absf(dir_x) < 28.0:
			dir_x = 45.0 if idx % 2 == 0 else -45.0
		_debris.append({
			"pos": origin + Vector2(randf_range(-6.0, 6.0), randf_range(-6.0, 4.0)),
			"vel": Vector2(dir_x, randf_range(-135.0, -72.0)),
			"floor_y": origin.y + randf_range(5.0, 14.0),
			"rot": randf() * TAU,
			"spin": randf_range(-11.0, 11.0),
			"size": randf_range(3.5, 6.0),
			"color": palette[idx % palette.size()],
			"age": 0.0,
			"lifetime": randf_range(0.50, 0.70),
		})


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


func _steer_circle(
	pos: Vector2,
	radius: float,
	obs_pos: Vector2,
	obs_radius: float,
	desired_dir: Vector2,
	side_seed: int
) -> Vector2:
	var to_obs: Vector2 = obs_pos - pos
	var check_r: float = radius + obs_radius + 18.0
	var dist_sq: float = to_obs.length_squared()
	if dist_sq >= check_r * check_r or dist_sq < 0.001:
		return Vector2.ZERO
	var dist: float = sqrt(dist_sq)
	var to_n: Vector2 = to_obs / dist
	if desired_dir.dot(to_n) <= 0.12:
		return Vector2.ZERO
	var cross: float = desired_dir.cross(to_n)
	var side: float = (1.0 if (side_seed & 1) == 0 else -1.0) if absf(cross) < 0.18 else -signf(cross)
	var perp := Vector2(-to_n.y, to_n.x)
	var weight: float = clampf(1.0 - (dist / check_r), 0.15, 1.0)
	return perp * side * (weight * 145.0)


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

	# Draw multi-shape solid biome obstacles with feathered drop shadow & blinking beacons
	for solid in _solids:
		var pos: Vector2 = solid["pos"] as Vector2
		var shape: String = str(solid.get("shape", "tower"))
		if shape == "wide":
			var is_bar: bool = int(solid.get("variant", 0)) == 0
			if shadow_tex != null:
				draw_texture_rect(
					shadow_tex, Rect2(pos + Vector2(-43.0, 9.0), Vector2(88.0, 22.0)), false, Color(1, 1, 1, 0.9)
				)
			var wtex: Texture2D = _tex_barricade if is_bar else _tex_console_wide
			if wtex != null:
				draw_texture_rect(wtex, Rect2(pos - Vector2(42.0, 20.0), Vector2(84.0, 40.0)), false)
			if is_bar:
				var amb := Color(1.0, 0.85, 0.2, led_blink)
				draw_rect(Rect2(pos + Vector2(-29.0, -15.0), Vector2(4.0, 4.0)), amb, true)
				draw_rect(Rect2(pos + Vector2(25.0, -15.0), Vector2(4.0, 4.0)), amb, true)
		elif shape == "hub":
			if shadow_tex != null:
				draw_texture_rect(
					shadow_tex, Rect2(pos + Vector2(-19.0, 8.0), Vector2(40.0, 16.0)), false, Color(1, 1, 1, 0.88)
				)
			if _tex_hub_round != null:
				draw_texture_rect(_tex_hub_round, Rect2(pos - Vector2(18.0, 18.0), Vector2(36.0, 36.0)), false)
			var h_col := Color(0.28, 0.96, 1.0, led_blink)
			draw_circle(pos + Vector2(0.0, -1.0), 3.0, h_col)
		else:
			if shadow_tex != null:
				draw_texture_rect(
					shadow_tex, Rect2(pos + Vector2(-21.0, 9.0), Vector2(52.0, 20.0)), false, Color(1, 1, 1, 0.9)
				)
			if _tex_solid != null:
				draw_texture_rect(_tex_solid, Rect2(pos - Vector2(24.0, 26.0), Vector2(48.0, 48.0)), false)
				var led_col := Color(_biome_led_color.r, _biome_led_color.g, _biome_led_color.b, led_blink)
				draw_rect(Rect2(pos + Vector2(8.0, -14.0), Vector2(3.0, 3.0)), led_col, true)

	# Draw destructible 3-stage Data Crates with hit shake, impact squash, and mini HP bar
	for crate in _crates:
		var pos: Vector2 = crate["pos"] as Vector2
		var r: float = float(crate["radius"])
		var hp: float = float(crate["hp"])
		var max_hp: float = float(crate["max_hp"])
		var hp_ratio: float = clampf(hp / maxf(1.0, max_hp), 0.0, 1.0)
		var flash: float = float(crate.get("flash", 0.0))
		var shake: float = float(crate.get("shake", 0.0))
		var squash_norm: float = clampf(float(crate.get("squash", 0.0)) / 0.16, 0.0, 1.0)

		if shadow_tex != null:
			draw_texture_rect(shadow_tex, Rect2(pos + Vector2(-15.0, 7.0), Vector2(36.0, 14.0)), false, Color(1, 1, 1, 0.85))
		else:
			draw_circle(pos + Vector2(0.0, r * 0.65), r * 0.82, Color(0.0, 0.0, 0.0, 0.34))

		var shake_off := Vector2.ZERO
		if shake > 0.0:
			shake_off = Vector2(randf_range(-2.6, 2.6), randf_range(-1.8, 1.8))
		elif hp_ratio <= 0.34:
			shake_off = Vector2(sin(_anim_time * 38.0 + float(crate.get("phase", 0.0))) * 0.8, 0.0)

		var scale_vec := Vector2(1.0 + 0.18 * squash_norm, 1.0 - 0.15 * squash_norm)
		var tint: Color = Color(2.4, 2.4, 2.4, 1.0) if flash > 0.0 else Color.WHITE
		var draw_center: Vector2 = pos + shake_off

		if _tex_crate_sheet != null:
			var fh: float = maxf(1.0, float(_tex_crate_sheet.get_height()))
			var fcount: int = maxi(1, int(round(float(_tex_crate_sheet.get_width()) / fh)))
			var fw: float = float(_tex_crate_sheet.get_width()) / float(fcount)
			var stage: int = 0 if hp_ratio > 0.66 else (1 if hp_ratio > 0.33 else 2)
			stage = mini(stage, fcount - 1)
			var src := Rect2(float(stage) * fw, 0.0, fw, fh)
			draw_set_transform(draw_center, 0.0, scale_vec)
			draw_texture_rect_region(_tex_crate_sheet, Rect2(-16.0, -16.0, 32.0, 32.0), src, tint)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		elif _tex_crate != null:
			draw_set_transform(draw_center, 0.0, scale_vec)
			draw_texture_rect(_tex_crate, Rect2(-16.0, -16.0, 32.0, 32.0), false, tint)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

		if hp < max_hp and hp > 0.0:
			var bar_w: float = 24.0
			var bar_pos: Vector2 = draw_center + Vector2(-bar_w * 0.5, -21.0)
			draw_rect(Rect2(bar_pos, Vector2(bar_w, 3.0)), Color("#2b1908"), true)
			draw_rect(Rect2(bar_pos, Vector2(bar_w * hp_ratio, 3.0)), Color("#fbbf24"), true)

	# Render spinning, bouncing break-apart debris shards
	for sh in _debris:
		var pos: Vector2 = sh["pos"] as Vector2
		var floor_y: float = float(sh["floor_y"])
		var alpha: float = 1.0 - clampf(float(sh["age"]) / maxf(0.1, float(sh["lifetime"])), 0.0, 1.0)
		var sz: float = float(sh["size"])
		var col: Color = sh["color"] as Color
		col.a = alpha
		if shadow_tex != null:
			draw_texture_rect(
				shadow_tex,
				Rect2(Vector2(pos.x - sz * 0.7, floor_y - 1.0), Vector2(sz * 1.4, sz * 0.5)),
				false,
				Color(1.0, 1.0, 1.0, 0.55 * alpha)
			)
		draw_set_transform(pos, float(sh["rot"]), Vector2.ONE)
		draw_rect(Rect2(-sz * 0.5, -sz * 0.35, sz, sz * 0.7), col, true)
		draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
