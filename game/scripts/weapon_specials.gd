class_name WeaponSpecials
extends RefCounted
## Handles Phase 3B special weapons: Git Revert boomerang, Firewall Trail, and Garbage Collector drone.

var _boomerangs: Array[Dictionary] = []
var _fire_tiles: Array[Dictionary] = []
var _drones: Array[Dictionary] = []
var _last_fire_pos: Vector2 = Vector2.INF
var _anim_time: float = 0.0
var _tex_boomerang: Texture2D = null
var _tex_firewall_sheet: Texture2D = null
var _tex_drone_sheet: Texture2D = null


func load_textures() -> void:
	_tex_boomerang = SpriteCache.get_tex("res://assets/sprites/proj_git_revert.png")
	_tex_firewall_sheet = SpriteCache.get_tex("res://assets/sprites/fx_firewall_sheet.png")
	if _tex_firewall_sheet == null:
		_tex_firewall_sheet = SpriteCache.get_tex("res://assets/sprites/fx_firewall_tile.png")
	_tex_drone_sheet = SpriteCache.get_tex("res://assets/sprites/drone_gc_sheet.png")
	if _tex_drone_sheet == null:
		_tex_drone_sheet = SpriteCache.get_tex("res://assets/sprites/drone_gc.png")


func advance_time(delta: float) -> void:
	_anim_time += delta


func reset() -> void:
	_boomerangs.clear()
	_fire_tiles.clear()
	_drones.clear()
	_last_fire_pos = Vector2.INF
	_anim_time = 0.0


func step_git_revert(
	delta: float,
	player: Player,
	cfg: Dictionary,
	st: Dictionary,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps,
	boss_manager: BossManager
) -> bool:
	var fired: bool = false
	var evolved: bool = bool(st.get("evolved", false))
	st["cooldown_timer"] = float(st["cooldown_timer"]) + delta
	var cd: float = float(cfg.get("base_cooldown", 1.45)) * float(st["cooldown_mult"]) * (0.75 if evolved else 1.0)
	if float(st["cooldown_timer"]) >= cd:
		var aim_pos: Vector2 = find_target_pos(
			player.global_position, enemy_manager, boss_manager, 420.0, arena_props, 185.0
		)
		var base_dir: Vector2 = player.facing_direction
		if aim_pos != Vector2.INF:
			base_dir = (aim_pos - player.global_position).normalized()
		st["cooldown_timer"] = 0.0
		fired = true
		var count: int = int(st.get("boomerang_count", 1)) + (1 if evolved else 0)
		var dmg: float = float(cfg.get("base_damage", 18.0)) * player.global_damage_multiplier * float(st["damage_mult"])
		if evolved:
			dmg *= 1.85
		var spd: float = float(cfg.get("base_speed", 330.0)) * (1.15 if evolved else 1.0)
		var out_time: float = float(cfg.get("base_out_time", 0.55)) * (1.15 if evolved else 1.0)
		var rad: float = 22.0 if evolved else 11.0
		for i in range(count):
			var spread: float = (float(i) - float(count - 1) * 0.5) * 0.34
			var dir: Vector2 = base_dir.rotated(spread)
			_boomerangs.append({
				"pos": player.global_position,
				"dir": dir,
				"speed": spd,
				"damage": dmg,
				"radius": rad,
				"out_time": out_time,
				"age": 0.0,
				"returning": false,
				"spin": 0.0,
				"evolved": evolved,
				"trail": [player.global_position],
				"hit_cd": {},
			})

	_update_boomerangs(delta, player, enemy_manager, vfx, arena_props, boss_manager)
	return fired


func step_firewall(
	delta: float,
	player: Player,
	cfg: Dictionary,
	st: Dictionary,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps,
	boss_manager: BossManager
) -> bool:
	var dropped: bool = false
	var evolved: bool = bool(st.get("evolved", false))
	st["cooldown_timer"] = float(st["cooldown_timer"]) + delta
	var cd: float = float(cfg.get("base_cooldown", 0.34)) * float(st["cooldown_mult"]) * (0.78 if evolved else 1.0)
	var moved_enough: bool = (
		_last_fire_pos == Vector2.INF
		or player.global_position.distance_squared_to(_last_fire_pos) >= 324.0
	)
	if float(st["cooldown_timer"]) >= cd and moved_enough:
		st["cooldown_timer"] = 0.0
		_last_fire_pos = player.global_position
		dropped = true
		var rad_scale: float = float(st.get("radius_mult", 1.0)) * (1.35 if evolved else 1.0)
		var rad: float = float(cfg.get("base_radius", 20.0)) * rad_scale
		var dur_scale: float = float(st.get("duration_mult", 1.0)) * (1.35 if evolved else 1.0)
		var dur: float = float(cfg.get("base_duration", 3.4)) * dur_scale
		var dmg: float = float(cfg.get("base_damage", 11.0)) * player.global_damage_multiplier * float(st["damage_mult"])
		if evolved:
			dmg *= 1.85
		_fire_tiles.append({
			"pos": player.global_position,
			"radius": rad,
			"damage": dmg,
			"lifetime": dur,
			"age": 0.0,
			"tick_timer": 0.0,
			"tick_interval": float(cfg.get("tick_interval", 0.38)) * (0.78 if evolved else 1.0),
			"evolved": evolved,
			"phase": randf() * TAU,
			"flip_x": randf() < 0.5,
			"ember_timer": randf_range(0.0, 0.25),
		})

	_update_fire_tiles(delta, enemy_manager, vfx, arena_props, boss_manager)
	return dropped


func step_gc_drone(
	delta: float,
	player: Player,
	cfg: Dictionary,
	st: Dictionary,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps,
	boss_manager: BossManager
) -> bool:
	var any_hit: bool = false
	var evolved: bool = bool(st.get("evolved", false))
	var target_count: int = int(st.get("drone_count", 1)) + (1 if evolved else 0)
	while _drones.size() < target_count:
		var ang: float = (float(_drones.size()) / float(maxi(1, target_count))) * TAU
		var spawn_p: Vector2 = player.global_position + Vector2.from_angle(ang) * 44.0
		_drones.append({
			"pos": spawn_p,
			"hit_cd": {},
			"orbit_phase": ang,
			"evolved": evolved,
			"return_timer": 0.0,
			"returning": false,
			"anchor_pos": player.global_position,
			"trail": [spawn_p],
		})

	var spd: float = float(cfg.get("base_speed", 185.0)) * float(st.get("speed_mult", 1.0)) * (1.2 if evolved else 1.0)
	var rad: float = float(cfg.get("base_radius", 14.0)) * (1.25 if evolved else 1.0)
	var dmg: float = float(cfg.get("base_damage", 10.0)) * player.global_damage_multiplier * float(st["damage_mult"])
	if evolved:
		dmg *= 1.65
	var hit_interval: float = float(cfg.get("hit_cooldown", 0.52)) * (0.8 if evolved else 1.0)
	var leash_r: float = float(cfg.get("base_leash_radius", 175.0)) * (1.15 if evolved else 1.0)
	var return_pause: float = float(cfg.get("return_pause", 0.42)) * (0.67 if evolved else 1.0)

	for idx in range(_drones.size()):
		var dr: Dictionary = _drones[idx]
		dr["evolved"] = evolved
		dr["anchor_pos"] = player.global_position
		var dpos: Vector2 = dr["pos"] as Vector2
		dr["orbit_phase"] = float(dr["orbit_phase"]) + delta * 2.2
		var orbit_pos: Vector2 = player.global_position + Vector2.from_angle(float(dr["orbit_phase"])) * 52.0
		var ret_t: float = maxf(0.0, float(dr.get("return_timer", 0.0)) - delta)
		dr["return_timer"] = ret_t
		dr["returning"] = ret_t > 0.0

		var desired_pos: Vector2 = orbit_pos
		if ret_t <= 0.0:
			var search_origin: Vector2 = (
				player.global_position + Vector2.from_angle(float(dr["orbit_phase"])) * 34.0
			)
			var search_r: float = maxf(60.0, leash_r - 34.0)
			var found_pos: Vector2 = find_target_pos(
				search_origin, enemy_manager, boss_manager, search_r, arena_props, search_r * 0.85
			)
			if found_pos != Vector2.INF:
				desired_pos = found_pos

		var dist_from_player: float = dpos.distance_to(player.global_position)
		var move_spd: float = spd * 1.45 if (dist_from_player > leash_r or ret_t > 0.0) else spd
		var to_t: Vector2 = desired_pos - dpos
		if to_t.length_squared() > 9.0:
			dpos += to_t.normalized() * minf(to_t.length(), move_spd * delta)
		var offset: Vector2 = dpos - player.global_position
		if offset.length() > leash_r + 24.0:
			dpos = player.global_position + offset.normalized() * (leash_r + 24.0)
		dr["pos"] = dpos
		if evolved:
			if not dr.has("trail"):
				dr["trail"] = []
			WeaponVfx.push_trail(dr["trail"] as Array, dpos, 6)

		var cds: Dictionary = dr["hit_cd"] as Dictionary
		_tick_cd_dict(cds, delta)
		var struck_threat: bool = false
		var hits: Array[Enemy] = enemy_manager.get_enemies_in_radius(dpos, rad)
		for enemy in hits:
			var eid: int = enemy.get_instance_id()
			if cds.has(eid):
				continue
			cds[eid] = hit_interval
			enemy_manager.damage_enemy(enemy, dmg, Vector2.ZERO, vfx)
			struck_threat = true
		if boss_manager != null and not cds.has(-99):
			if boss_manager.damage_bosses_in_radius(dpos, rad, dmg, vfx):
				cds[-99] = hit_interval
				struck_threat = true
		if struck_threat:
			any_hit = true
		if struck_threat and ret_t <= 0.0:
			dr["return_timer"] = return_pause
			dr["returning"] = true
		if struck_threat and evolved and vfx != null:
			vfx.add_evo_impact(dpos, Color("#39ff14"))
		if arena_props != null:
			arena_props.damage_crates_in_radius(dpos, rad, dmg * delta * 2.0, vfx)
	return any_hit


func draw_all(canvas: CanvasItem) -> void:
	var shadow_tex: Texture2D = SpriteCache.get_shadow_tex()

	# Firewall animated flames, Zero-Trust Mesh laser links & plasma base rings
	WeaponVfx.draw_firewall_mesh(canvas, _fire_tiles, _anim_time)
	for tile in _fire_tiles:
		var pos: Vector2 = tile["pos"] as Vector2
		var rad: float = float(tile["radius"])
		var age: float = float(tile["age"])
		var life_ratio: float = 1.0 - clampf(age / maxf(0.1, float(tile["lifetime"])), 0.0, 1.0)
		var spawn_pop: float = clampf(age / 0.14, 0.25, 1.0)
		var phase: float = float(tile.get("phase", 0.0))
		var flicker: float = 0.88 + 0.12 * sin(_anim_time * 16.0 + phase)
		var evolved: bool = bool(tile["evolved"])
		var base_col := Color(1.0, 0.18, 0.52) if evolved else Color(1.0, 0.42, 0.04)
		var fade: float = life_ratio * flicker * spawn_pop

		# Glowing ember ground pool + outer scorching ring
		canvas.draw_circle(pos, rad * 0.96, Color(base_col.r, base_col.g, base_col.b, 0.26 * fade))
		canvas.draw_arc(pos, rad * 0.92, 0.0, TAU, 20, Color(1.0, 0.88, 0.28, 0.52 * fade), 1.6)
		if evolved:
			canvas.draw_arc(pos, rad * 1.08, 0.0, TAU, 22, Color(1.0, 0.22, 0.58, 0.6 * fade), 1.8)

		if _tex_firewall_sheet != null:
			var fh: float = maxf(1.0, float(_tex_firewall_sheet.get_height()))
			var fcount: int = maxi(1, int(round(float(_tex_firewall_sheet.get_width()) / fh)))
			var fw: float = float(_tex_firewall_sheet.get_width()) / float(fcount)
			var fidx: int = int(floor((_anim_time * 10.0) + phase * 2.0)) % fcount
			var src := Rect2(float(fidx) * fw, 0.0, fw, fh)
			var sz: float = rad * 1.65 * spawn_pop * (0.78 + 0.22 * life_ratio)
			var stretch_y: float = 1.0 + 0.10 * sin(_anim_time * 18.0 + phase)
			var sx: float = -1.0 if bool(tile.get("flip_x", false)) else 1.0
			var tint := Color(1.25, 0.72, 1.15, 0.95 * fade) if evolved else Color(1.2, 1.08, 0.95, 0.95 * fade)
			canvas.draw_set_transform(pos + Vector2(0.0, -3.0 * spawn_pop), 0.0, Vector2(sx, stretch_y))
			canvas.draw_texture_rect_region(_tex_firewall_sheet, Rect2(-sz * 0.5, -sz * 0.55, sz, sz), src, tint)
			canvas.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)

	# Git Revert spinning boomerangs / Force Push --hard solar saw-discs
	for b in _boomerangs:
		var pos: Vector2 = b["pos"] as Vector2
		var evolved: bool = bool(b["evolved"])
		if evolved:
			if shadow_tex != null:
				canvas.draw_texture_rect(
					shadow_tex, Rect2(pos + Vector2(-13.0, 12.0), Vector2(26.0, 10.0)), false, Color(1, 1, 1, 0.7)
				)
			WeaponVfx.draw_evolved_boomerang(canvas, b, _tex_boomerang)
			continue
		var sz: float = 20.0
		var spin: float = float(b["spin"])
		var arc_col := Color("#00f5d4")
		if shadow_tex != null:
			canvas.draw_texture_rect(
				shadow_tex, Rect2(pos + Vector2(-9.0, 9.0), Vector2(18.0, 7.0)), false, Color(1, 1, 1, 0.6)
			)
		canvas.draw_arc(pos, sz * 0.55, spin, spin + PI * 1.15, 12, Color(arc_col.r, arc_col.g, arc_col.b, 0.75), 2.0)
		if _tex_boomerang != null:
			canvas.draw_set_transform(pos, spin, Vector2.ONE)
			canvas.draw_texture_rect(_tex_boomerang, Rect2(-sz * 0.5, -sz * 0.5, sz, sz), false, Color.WHITE)
			canvas.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		else:
			canvas.draw_circle(pos, float(b["radius"]), Color("#00f5d4"))

	# Garbage Collector animated hunter drones / Auto-Scaler Swarm interceptors
	for dr in _drones:
		var pos: Vector2 = dr["pos"] as Vector2
		var evolved: bool = bool(dr["evolved"])
		var phase: float = float(dr["orbit_phase"])
		var bob_y: float = sin(_anim_time * 6.0 + phase) * 2.5
		if shadow_tex != null:
			canvas.draw_texture_rect(
				shadow_tex,
				Rect2(pos + Vector2(-11.0, 10.0), Vector2(22.0, 9.0)),
				false,
				Color(1.0, 1.0, 1.0, 0.72)
			)
		var draw_pos: Vector2 = pos + Vector2(0.0, bob_y)
		if evolved:
			WeaponVfx.draw_evolved_drone(canvas, dr, draw_pos, _tex_drone_sheet, _anim_time)
			continue
		var sz: float = 22.0
		if bool(dr.get("returning", false)):
			var anchor: Vector2 = dr.get("anchor_pos", pos) as Vector2
			canvas.draw_line(anchor, draw_pos, Color(0.22, 1.0, 0.35, 0.16), 1.0)
		canvas.draw_circle(draw_pos, sz * 0.55, Color(0.22, 1.0, 0.12, 0.22))
		if _tex_drone_sheet != null:
			var fh: float = maxf(1.0, float(_tex_drone_sheet.get_height()))
			var fcount: int = maxi(1, int(round(float(_tex_drone_sheet.get_width()) / fh)))
			var fw: float = float(_tex_drone_sheet.get_width()) / float(fcount)
			var fidx: int = int(_anim_time * 8.0) % fcount
			var src := Rect2(float(fidx) * fw, 0.0, fw, fh)
			canvas.draw_texture_rect_region(
				_tex_drone_sheet,
				Rect2(draw_pos - Vector2(sz, sz) * 0.5, Vector2(sz, sz)),
				src,
				Color.WHITE
			)
		else:
			canvas.draw_circle(draw_pos, 10.0, Color("#39ff14"))


func append_glow_points(out: Array[Dictionary]) -> void:
	for tile in _fire_tiles:
		var life_ratio: float = 1.0 - clampf(float(tile["age"]) / maxf(0.1, float(tile["lifetime"])), 0.0, 1.0)
		var evolved: bool = bool(tile["evolved"])
		var flicker: float = 0.5 + 0.5 * sin(_anim_time * 15.0 + float(tile.get("phase", 0.0)))
		var outer_col := Color("#ff2e97") if evolved else Color("#ff6b00")
		var core_col := Color("#ffd6f5") if evolved else Color("#ffe600")
		var rad: float = float(tile["radius"])
		var tpos: Vector2 = tile["pos"] as Vector2
		# Flickering double-layer firelight illuminating floor tiles
		out.append({
			"pos": tpos,
			"radius": rad * 2.55,
			"color": outer_col,
			"alpha": (0.34 + 0.11 * flicker) * life_ratio,
		})
		out.append({
			"pos": tpos,
			"radius": rad * 1.15,
			"color": core_col,
			"alpha": (0.52 + 0.14 * flicker) * life_ratio,
		})
	for b in _boomerangs:
		var evo_b: bool = bool(b["evolved"])
		var col := Color("#ffe600") if evo_b else Color("#00f5d4")
		out.append({
			"pos": b["pos"] as Vector2,
			"radius": 60.0 if evo_b else 34.0,
			"color": col,
			"alpha": 0.68 if evo_b else 0.45,
		})
	for dr in _drones:
		var evo_d: bool = bool(dr["evolved"])
		out.append({
			"pos": dr["pos"] as Vector2,
			"radius": 56.0 if evo_d else 36.0,
			"color": Color("#39ff14"),
			"alpha": 0.65 if evo_d else 0.4,
		})


func _update_boomerangs(
	delta: float,
	player: Player,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps,
	boss_manager: BossManager
) -> void:
	var i: int = _boomerangs.size() - 1
	while i >= 0:
		var b: Dictionary = _boomerangs[i]
		var evo_b: bool = bool(b["evolved"])
		b["age"] = float(b["age"]) + delta
		b["spin"] = float(b["spin"]) + delta * (21.0 if evo_b else 15.0)
		var pos: Vector2 = b["pos"] as Vector2
		var spd: float = float(b["speed"])
		if not bool(b["returning"]):
			pos += (b["dir"] as Vector2) * spd * delta
			if float(b["age"]) >= float(b["out_time"]):
				b["returning"] = true
				(b["hit_cd"] as Dictionary).clear()
		else:
			var to_p: Vector2 = player.global_position - pos
			if to_p.length_squared() <= 400.0 or float(b["age"]) >= 3.2:
				_boomerangs.remove_at(i)
				i -= 1
				continue
			pos += to_p.normalized() * (spd * 1.25) * delta
		b["pos"] = pos
		if evo_b:
			if not b.has("trail"):
				b["trail"] = []
			WeaponVfx.push_trail(b["trail"] as Array, pos, 6)
			if vfx != null and randf() < 0.45:
				vfx.add_ember_spark(pos, Color("#ffe600"))

		var rad: float = float(b["radius"])
		var dmg: float = float(b["damage"])
		var hit_map: Dictionary = b["hit_cd"] as Dictionary
		var hits: Array[Enemy] = enemy_manager.get_enemies_in_radius(pos, rad)
		for enemy in hits:
			var eid: int = enemy.get_instance_id()
			if hit_map.has(eid):
				continue
			hit_map[eid] = true
			var kb: Vector2 = (b["dir"] as Vector2) * (120.0 if evo_b else 85.0)
			enemy_manager.damage_enemy(enemy, dmg, kb, vfx)
			if evo_b and vfx != null:
				vfx.add_evo_impact(pos, Color("#ffe600"))
		if boss_manager != null and not hit_map.has(-99):
			if boss_manager.damage_bosses_in_radius(pos, rad, dmg, vfx):
				hit_map[-99] = true
				if evo_b and vfx != null:
					vfx.add_evo_impact(pos, Color("#ffe600"))
		if arena_props != null:
			arena_props.damage_crates_in_radius(pos, rad, dmg * delta * 5.0, vfx)
		i -= 1


func _update_fire_tiles(
	delta: float,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps,
	boss_manager: BossManager
) -> void:
	var i: int = _fire_tiles.size() - 1
	while i >= 0:
		var tile: Dictionary = _fire_tiles[i]
		tile["age"] = float(tile["age"]) + delta
		if float(tile["age"]) >= float(tile["lifetime"]):
			_fire_tiles.remove_at(i)
			i -= 1
			continue
		tile["ember_timer"] = float(tile.get("ember_timer", 0.0)) + delta
		if vfx != null and float(tile["ember_timer"]) >= 0.26:
			tile["ember_timer"] = 0.0
			var ember_col := Color("#ff7aa2") if bool(tile["evolved"]) else (
				Color("#ffe600") if randf() < 0.5 else Color("#ff6b00")
			)
			vfx.add_ember_spark(tile["pos"] as Vector2, ember_col)
		tile["tick_timer"] = float(tile["tick_timer"]) + delta
		if float(tile["tick_timer"]) >= float(tile["tick_interval"]):
			tile["tick_timer"] = 0.0
			var pos: Vector2 = tile["pos"] as Vector2
			var rad: float = float(tile["radius"])
			var dmg: float = float(tile["damage"])
			var hits: Array[Enemy] = enemy_manager.get_enemies_in_radius(pos, rad)
			for enemy in hits:
				enemy_manager.damage_enemy(enemy, dmg, Vector2.ZERO, vfx)
			if boss_manager != null:
				boss_manager.damage_bosses_in_radius(pos, rad, dmg, vfx)
			if arena_props != null:
				arena_props.damage_crates_in_radius(pos, rad, dmg, vfx)
		i -= 1


static func find_closest_threat(
	origin: Vector2,
	enemy_manager: EnemyManager,
	boss_manager: BossManager,
	max_range: float
) -> Vector2:
	var best_pos := Vector2.INF
	var best_sq: float = max_range * max_range if max_range < INF else INF
	var closest: Enemy = enemy_manager.find_closest_enemy(origin, max_range)
	if closest != null:
		best_pos = closest.global_position
		best_sq = origin.distance_squared_to(best_pos)
	if boss_manager != null:
		var bpos: Vector2 = boss_manager.find_closest_boss_pos(origin, max_range)
		if bpos != Vector2.INF and origin.distance_squared_to(bpos) < best_sq:
			best_pos = bpos
	return best_pos


static func find_target_pos(
	origin: Vector2,
	enemy_manager: EnemyManager,
	boss_manager: BossManager,
	max_range: float = INF,
	arena_props: ArenaProps = null,
	crate_range: float = 180.0
) -> Vector2:
	var engage_range: float = minf(max_range, 240.0)
	var near_threat: Vector2 = find_closest_threat(origin, enemy_manager, boss_manager, engage_range)
	if near_threat != Vector2.INF:
		return near_threat
	if arena_props != null:
		var cpos: Vector2 = arena_props.find_closest_crate_pos(origin, minf(max_range, crate_range))
		if cpos != Vector2.INF:
			return cpos
	if max_range > engage_range:
		return find_closest_threat(origin, enemy_manager, boss_manager, max_range)
	return Vector2.INF


func _tick_cd_dict(cds: Dictionary, delta: float) -> void:
	var expired: Array = []
	for k in cds.keys():
		var rem: float = float(cds[k]) - delta
		if rem <= 0.0:
			expired.append(k)
		else:
			cds[k] = rem
	for k in expired:
		cds.erase(k)
