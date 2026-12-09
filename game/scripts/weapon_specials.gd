class_name WeaponSpecials
extends RefCounted
## Handles Phase 3B special weapons: Git Revert boomerang, Firewall Trail, and Garbage Collector drone.

var _boomerangs: Array[Dictionary] = []
var _fire_tiles: Array[Dictionary] = []
var _drones: Array[Dictionary] = []
var _last_fire_pos: Vector2 = Vector2.INF
var _tex_boomerang: Texture2D = null
var _tex_firewall: Texture2D = null
var _tex_drone: Texture2D = null


func load_textures() -> void:
	_tex_boomerang = SpriteCache.get_tex("res://assets/sprites/proj_git_revert.png")
	_tex_firewall = SpriteCache.get_tex("res://assets/sprites/fx_firewall_tile.png")
	_tex_drone = SpriteCache.get_tex("res://assets/sprites/drone_gc.png")


func reset() -> void:
	_boomerangs.clear()
	_fire_tiles.clear()
	_drones.clear()
	_last_fire_pos = Vector2.INF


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
		var aim_pos: Vector2 = _find_target_pos(player.global_position, enemy_manager, boss_manager, 420.0)
		var base_dir: Vector2 = player.facing_direction
		if aim_pos != Vector2.INF:
			base_dir = (aim_pos - player.global_position).normalized()
		st["cooldown_timer"] = 0.0
		fired = true
		var count: int = int(st.get("boomerang_count", 1)) + (1 if evolved else 0)
		var dmg: float = float(cfg.get("base_damage", 18.0)) * player.global_damage_multiplier * float(st["damage_mult"])
		if evolved:
			dmg *= 1.65
		var spd: float = float(cfg.get("base_speed", 330.0)) * (1.15 if evolved else 1.0)
		var out_time: float = float(cfg.get("base_out_time", 0.55)) * (1.15 if evolved else 1.0)
		var rad: float = 16.0 if evolved else 11.0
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
			dmg *= 1.65
		_fire_tiles.append({
			"pos": player.global_position,
			"radius": rad,
			"damage": dmg,
			"lifetime": dur,
			"age": 0.0,
			"tick_timer": 0.0,
			"tick_interval": float(cfg.get("tick_interval", 0.38)) * (0.78 if evolved else 1.0),
			"evolved": evolved,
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
) -> void:
	var evolved: bool = bool(st.get("evolved", false))
	var target_count: int = int(st.get("drone_count", 1)) + (1 if evolved else 0)
	while _drones.size() < target_count:
		var ang: float = (float(_drones.size()) / float(maxi(1, target_count))) * TAU
		_drones.append({
			"pos": player.global_position + Vector2.from_angle(ang) * 44.0,
			"hit_cd": {},
			"orbit_phase": ang,
			"evolved": evolved,
		})

	var spd: float = float(cfg.get("base_speed", 235.0)) * float(st.get("speed_mult", 1.0)) * (1.3 if evolved else 1.0)
	var rad: float = float(cfg.get("base_radius", 15.0)) * (1.35 if evolved else 1.0)
	var dmg: float = float(cfg.get("base_damage", 14.0)) * player.global_damage_multiplier * float(st["damage_mult"])
	if evolved:
		dmg *= 1.6
	var hit_interval: float = float(cfg.get("hit_cooldown", 0.36)) * (0.75 if evolved else 1.0)

	for idx in range(_drones.size()):
		var dr: Dictionary = _drones[idx]
		dr["evolved"] = evolved
		var dpos: Vector2 = dr["pos"] as Vector2
		dr["orbit_phase"] = float(dr["orbit_phase"]) + delta * 2.2
		var desired_pos: Vector2 = _find_target_pos(dpos, enemy_manager, boss_manager, 320.0)
		if desired_pos == Vector2.INF or dpos.distance_to(player.global_position) > 360.0:
			desired_pos = player.global_position + Vector2.from_angle(float(dr["orbit_phase"])) * 54.0
		var to_t: Vector2 = desired_pos - dpos
		if to_t.length_squared() > 9.0:
			dpos += to_t.normalized() * minf(to_t.length(), spd * delta)
		dr["pos"] = dpos

		var cds: Dictionary = dr["hit_cd"] as Dictionary
		_tick_cd_dict(cds, delta)
		var hits: Array[Enemy] = enemy_manager.get_enemies_in_radius(dpos, rad)
		for enemy in hits:
			var eid: int = enemy.get_instance_id()
			if cds.has(eid):
				continue
			cds[eid] = hit_interval
			enemy_manager.damage_enemy(enemy, dmg, Vector2.ZERO, vfx)
		if boss_manager != null and not cds.has(-99):
			if boss_manager.damage_bosses_in_radius(dpos, rad, dmg, vfx):
				cds[-99] = hit_interval
		if arena_props != null:
			arena_props.damage_crates_in_radius(dpos, rad, dmg * delta * 3.0, vfx)


func draw_all(canvas: CanvasItem) -> void:
	# Firewall burning hazard tiles
	for tile in _fire_tiles:
		var pos: Vector2 = tile["pos"] as Vector2
		var rad: float = float(tile["radius"])
		var life_ratio: float = 1.0 - clampf(float(tile["age"]) / maxf(0.1, float(tile["lifetime"])), 0.0, 1.0)
		var evolved: bool = bool(tile["evolved"])
		var fill_c: Color = Color(1.0, 0.15, 0.45, 0.24 * life_ratio) if evolved else Color(1.0, 0.45, 0.0, 0.22 * life_ratio)
		canvas.draw_circle(pos, rad, fill_c)
		if _tex_firewall != null:
			var sz: float = rad * 1.5
			var tint := Color(1.0, 0.65, 0.9, 0.85 * life_ratio) if evolved else Color(1.0, 1.0, 1.0, 0.85 * life_ratio)
			canvas.draw_texture_rect(_tex_firewall, Rect2(pos - Vector2(sz, sz) * 0.5, Vector2(sz, sz)), false, tint)

	# Git Revert spinning boomerangs
	for b in _boomerangs:
		var pos: Vector2 = b["pos"] as Vector2
		var evolved: bool = bool(b["evolved"])
		var sz: float = 28.0 if evolved else 20.0
		var tint: Color = Color("#ffe600") if evolved else Color.WHITE
		if _tex_boomerang != null:
			canvas.draw_set_transform(pos, float(b["spin"]), Vector2.ONE)
			canvas.draw_texture_rect(_tex_boomerang, Rect2(-sz * 0.5, -sz * 0.5, sz, sz), false, tint)
			canvas.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		else:
			canvas.draw_circle(pos, float(b["radius"]), Color("#00f5d4"))

	# Garbage Collector autonomous hunter drones
	for dr in _drones:
		var pos: Vector2 = dr["pos"] as Vector2
		var evolved: bool = bool(dr["evolved"])
		var sz: float = 28.0 if evolved else 22.0
		canvas.draw_circle(pos, sz * 0.52, Color(0.22, 1.0, 0.12, 0.18))
		if _tex_drone != null:
			var tint: Color = Color(0.75, 1.0, 0.95, 1.0) if evolved else Color.WHITE
			canvas.draw_texture_rect(_tex_drone, Rect2(pos - Vector2(sz, sz) * 0.5, Vector2(sz, sz)), false, tint)
		else:
			canvas.draw_circle(pos, 10.0, Color("#39ff14"))


func append_glow_points(out: Array[Dictionary]) -> void:
	for tile in _fire_tiles:
		var life_ratio: float = 1.0 - clampf(float(tile["age"]) / maxf(0.1, float(tile["lifetime"])), 0.0, 1.0)
		var evolved: bool = bool(tile["evolved"])
		var col := Color("#ff2e97") if evolved else Color("#ff7a00")
		out.append({
			"pos": tile["pos"] as Vector2,
			"radius": float(tile["radius"]) * 1.9,
			"color": col,
			"alpha": 0.28 * life_ratio,
		})
	for b in _boomerangs:
		var col := Color("#ffe600") if bool(b["evolved"]) else Color("#00f5d4")
		out.append({"pos": b["pos"] as Vector2, "radius": 30.0, "color": col, "alpha": 0.36})
	for dr in _drones:
		out.append({"pos": dr["pos"] as Vector2, "radius": 32.0, "color": Color("#39ff14"), "alpha": 0.32})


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
		b["age"] = float(b["age"]) + delta
		b["spin"] = float(b["spin"]) + delta * 15.0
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

		var rad: float = float(b["radius"])
		var dmg: float = float(b["damage"])
		var hit_map: Dictionary = b["hit_cd"] as Dictionary
		var hits: Array[Enemy] = enemy_manager.get_enemies_in_radius(pos, rad)
		for enemy in hits:
			var eid: int = enemy.get_instance_id()
			if hit_map.has(eid):
				continue
			hit_map[eid] = true
			var kb: Vector2 = (b["dir"] as Vector2) * 85.0
			enemy_manager.damage_enemy(enemy, dmg, kb, vfx)
		if boss_manager != null and not hit_map.has(-99):
			if boss_manager.damage_bosses_in_radius(pos, rad, dmg, vfx):
				hit_map[-99] = true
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


func _find_target_pos(
	origin: Vector2,
	enemy_manager: EnemyManager,
	boss_manager: BossManager,
	max_range: float
) -> Vector2:
	var best_pos := Vector2.INF
	var best_sq: float = max_range * max_range
	var closest: Enemy = enemy_manager.find_closest_enemy(origin, max_range)
	if closest != null:
		best_pos = closest.global_position
		best_sq = origin.distance_squared_to(best_pos)
	if boss_manager != null:
		var bpos: Vector2 = boss_manager.find_closest_boss_pos(origin, max_range)
		if bpos != Vector2.INF and origin.distance_squared_to(bpos) < best_sq:
			best_pos = bpos
	return best_pos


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
