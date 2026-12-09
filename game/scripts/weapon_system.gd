class_name WeaponSystem
extends Node2D
## Runs all 7 auto-firing weapons, Ultimate Evolutions, and Boss/Crate combat interactions.

signal weapon_fired(weapon_id: String)
signal shield_hit

const SHIELD_ORB_RADIUS: float = 8.0
const PROJECTILE_MAX_LIFETIME: float = 4.0

var max_active_weapons: int = 5
var weapon_configs: Dictionary = {}
var active_weapons: Array[String] = []
var weapon_states: Dictionary = {}

var _projectiles: Array[Dictionary] = []
var _orbit_angle: float = 0.0
var _orbit_positions: Array[Vector2] = []
var _orbit_hit_cooldowns: Dictionary = {}

var _pulse_active: bool = false
var _pulse_elapsed: float = 0.0
var _pulse_visual_radius: float = 0.0
var _pulse_origin: Vector2 = Vector2.ZERO
var _pulse_hit_ids: Dictionary = {}
var _pulse_evolved_visual: bool = false

var _specials := WeaponSpecials.new()
var _tex_tracer: Texture2D = null
var _tex_codespray: Texture2D = null
var _tex_flexbox_orb: Texture2D = null


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	var mat := CanvasItemMaterial.new()
	mat.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	material = mat
	_tex_tracer = SpriteCache.get_tex("res://assets/sprites/proj_tracer.png")
	_tex_codespray = SpriteCache.get_tex("res://assets/sprites/proj_codespray.png")
	_tex_flexbox_orb = SpriteCache.get_tex("res://assets/sprites/orb_flexbox.png")
	_specials.load_textures()


func configure(weapons_json: Dictionary) -> void:
	max_active_weapons = int(weapons_json.get("max_active_weapons", 5))
	weapon_configs = weapons_json.get("weapons", {}) as Dictionary


func reset_for_run() -> void:
	active_weapons.clear()
	weapon_states.clear()
	_projectiles.clear()
	_orbit_angle = 0.0
	_orbit_positions.clear()
	_orbit_hit_cooldowns.clear()
	_pulse_active = false
	_pulse_elapsed = 0.0
	_pulse_visual_radius = 0.0
	_pulse_hit_ids.clear()
	_pulse_evolved_visual = false
	_specials.reset()
	unlock_weapon("homing")
	queue_redraw()


func unlock_weapon(weapon_id: String) -> bool:
	if has_weapon(weapon_id) or active_weapons.size() >= max_active_weapons:
		return false
	if not weapon_configs.has(weapon_id):
		return false
	var cfg: Dictionary = weapon_configs[weapon_id] as Dictionary
	active_weapons.append(weapon_id)
	weapon_states[weapon_id] = _build_initial_state(weapon_id, cfg)
	return true


func evolve_weapon(weapon_id: String, evolved_name: String) -> void:
	if not has_weapon(weapon_id):
		return
	var st: Dictionary = weapon_states[weapon_id] as Dictionary
	st["evolved"] = true
	st["evolved_name"] = evolved_name
	st["level"] = int(st.get("level", 1)) + 1


func is_evolved(weapon_id: String) -> bool:
	if not has_weapon(weapon_id):
		return false
	return bool((weapon_states[weapon_id] as Dictionary).get("evolved", false))


func has_weapon(weapon_id: String) -> bool:
	return active_weapons.has(weapon_id)


func can_unlock_more() -> bool:
	return active_weapons.size() < max_active_weapons


func get_state(weapon_id: String) -> Dictionary:
	return weapon_states.get(weapon_id, {}) as Dictionary


func get_hud_summary() -> String:
	var parts: Array[String] = []
	var short_names: Dictionary = {
		"homing": "TRC",
		"orbiting": "FLX",
		"pulse": "LNT",
		"codespray": "SPY",
		"git_revert": "GRV",
		"firewall": "FWL",
		"gc_drone": "GCD",
	}
	for w_id in active_weapons:
		var st: Dictionary = weapon_states[w_id] as Dictionary
		var tag: String = str(short_names.get(w_id, w_id.to_upper()))
		if bool(st.get("evolved", false)):
			parts.append("%s*" % tag)
		else:
			parts.append("%s Lv%d" % [tag, int(st.get("level", 1))])
	return " | ".join(parts)


func step_weapons(
	delta: float,
	player: Player,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps = null,
	boss_manager: BossManager = null
) -> void:
	_specials.advance_time(delta)
	if has_weapon("homing"):
		_step_homing(delta, player, enemy_manager, boss_manager, arena_props)
	if has_weapon("orbiting"):
		_step_orbiting(delta, player, enemy_manager, vfx, arena_props, boss_manager)
	if has_weapon("pulse"):
		_step_pulse(delta, player, enemy_manager, vfx, arena_props, boss_manager)
	if has_weapon("codespray"):
		_step_codespray(delta, player, enemy_manager, boss_manager, arena_props)
	if has_weapon("git_revert"):
		var fired: bool = _specials.step_git_revert(
			delta, player, weapon_configs["git_revert"] as Dictionary,
			weapon_states["git_revert"] as Dictionary, enemy_manager, vfx, arena_props, boss_manager
		)
		if fired:
			weapon_fired.emit("git_revert")
	if has_weapon("firewall"):
		var lit: bool = _specials.step_firewall(
			delta, player, weapon_configs["firewall"] as Dictionary,
			weapon_states["firewall"] as Dictionary, enemy_manager, vfx, arena_props, boss_manager
		)
		if lit:
			weapon_fired.emit("firewall")
	if has_weapon("gc_drone"):
		_specials.step_gc_drone(
			delta, player, weapon_configs["gc_drone"] as Dictionary,
			weapon_states["gc_drone"] as Dictionary, enemy_manager, vfx, arena_props, boss_manager
		)

	_step_projectiles(delta, enemy_manager, vfx, arena_props, boss_manager)
	queue_redraw()


func _build_initial_state(weapon_id: String, cfg: Dictionary) -> Dictionary:
	var base: Dictionary = {
		"level": 1,
		"evolved": false,
		"evolved_name": "",
		"cooldown_timer": 0.0,
		"damage_mult": 1.0,
		"cooldown_mult": 1.0,
	}
	match weapon_id:
		"homing":
			base["projectile_count"] = int(cfg.get("base_projectile_count", 1))
			base["projectile_speed"] = float(cfg.get("base_projectile_speed", 220.0))
		"orbiting":
			base["orb_count"] = int(cfg.get("base_orb_count", 1))
			base["orbit_radius"] = float(cfg.get("base_orbit_radius", 52.0))
			base["orbit_speed_mult"] = 1.0
		"pulse":
			base["radius_mult"] = 1.0
		"codespray":
			base["projectile_count"] = int(cfg.get("base_projectile_count", 6))
			base["spread_deg"] = float(cfg.get("base_spread_deg", 45.0))
			base["range"] = float(cfg.get("base_range", 160.0))
			base["double_barrel"] = false
		"git_revert":
			base["boomerang_count"] = int(cfg.get("base_boomerang_count", 1))
		"firewall":
			base["radius_mult"] = 1.0
			base["duration_mult"] = 1.0
		"gc_drone":
			base["drone_count"] = int(cfg.get("base_drone_count", 1))
			base["speed_mult"] = 1.0
	return base


func _step_homing(
	delta: float,
	player: Player,
	enemy_manager: EnemyManager,
	boss_manager: BossManager,
	arena_props: ArenaProps = null
) -> void:
	var cfg: Dictionary = weapon_configs["homing"] as Dictionary
	var st: Dictionary = weapon_states["homing"] as Dictionary
	var evolved: bool = bool(st.get("evolved", false))
	st["cooldown_timer"] = float(st["cooldown_timer"]) + delta
	var cd: float = float(cfg.get("base_cooldown", 0.5)) * float(st["cooldown_mult"]) * (0.72 if evolved else 1.0)
	if float(st["cooldown_timer"]) < cd:
		return

	var max_range: float = float(cfg.get("base_range", 350.0)) * (1.2 if evolved else 1.0)
	var target_pos: Vector2 = WeaponSpecials.find_target_pos(
		player.global_position, enemy_manager, boss_manager, max_range, arena_props
	)
	if target_pos == Vector2.INF:
		return

	st["cooldown_timer"] = 0.0
	weapon_fired.emit("homing")
	var base_angle: float = (target_pos - player.global_position).angle()
	var count: int = int(st["projectile_count"]) + (1 if evolved else 0)
	var base_spread: float = float(cfg.get("spread_angle_deg", 34.0))
	var step_rad: float = deg_to_rad(minf(base_spread, 150.0 / float(count - 1))) if count > 1 else 0.0
	var start_angle: float = base_angle - step_rad * float(count - 1) * 0.5
	var dmg: float = float(cfg.get("base_damage", 10.0)) * player.global_damage_multiplier * float(st["damage_mult"])
	if evolved:
		dmg *= 1.5
	var spd: float = float(st["projectile_speed"]) * (1.35 if evolved else 1.0)
	var turn_rate: float = float(cfg.get("turn_rate_rad", 6.5))
	var col := Color("#fff066") if evolved else Color(str(cfg.get("color", "#ffe600")))

	for i in range(count):
		var ang: float = start_angle + float(i) * step_rad
		var launch_off: Vector2 = Vector2.from_angle(ang) * (8.0 if count > 1 else 0.0)
		_projectiles.append({
			"pos": player.global_position + launch_off,
			"vel": Vector2.from_angle(ang) * spd,
			"speed": spd,
			"damage": dmg,
			"radius": 6.0 if evolved else 4.5,
			"color": col,
			"homing": true,
			"homing_delay": 0.16 if count > 1 else 0.0,
			"turn_rate": turn_rate,
			"max_range": max_range,
			"traveled": 0.0,
			"age": 0.0,
			"knockback": 85.0,
			"pierce": 3 if evolved else 1,
			"hit_ids": {},
		})


func _step_orbiting(
	delta: float,
	player: Player,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps,
	boss_manager: BossManager
) -> void:
	var cfg: Dictionary = weapon_configs["orbiting"] as Dictionary
	var st: Dictionary = weapon_states["orbiting"] as Dictionary
	var evolved: bool = bool(st.get("evolved", false))
	var orb_count: int = int(st["orb_count"])
	_orbit_positions.clear()
	if orb_count <= 0:
		return

	var speed_mult: float = float(st["orbit_speed_mult"]) * (1.45 if evolved else 1.0)
	var orbit_speed: float = float(cfg.get("base_orbit_speed_rad", 3.0)) * speed_mult
	_orbit_angle = fmod(_orbit_angle + orbit_speed * delta, TAU)
	var orbit_r: float = float(st["orbit_radius"])
	var dmg: float = float(cfg.get("base_damage", 15.0)) * player.global_damage_multiplier * float(st["damage_mult"])
	if evolved:
		dmg *= 1.45
	var hit_cd: float = float(cfg.get("hit_cooldown", 0.5)) * (0.75 if evolved else 1.0)

	var expired_keys: Array = []
	for enemy_key in _orbit_hit_cooldowns.keys():
		var rem: float = float(_orbit_hit_cooldowns[enemy_key]) - delta
		if rem <= 0.0:
			expired_keys.append(enemy_key)
		else:
			_orbit_hit_cooldowns[enemy_key] = rem
	for k in expired_keys:
		_orbit_hit_cooldowns.erase(k)

	for i in range(orb_count):
		var ang: float = _orbit_angle + (float(i) / float(orb_count)) * TAU
		_orbit_positions.append(player.global_position + Vector2.from_angle(ang) * orbit_r)
	if evolved:
		var outer_count: int = mini(orb_count, 3)
		for j in range(outer_count):
			var out_ang: float = -_orbit_angle * 0.8 + (float(j) / float(outer_count)) * TAU
			_orbit_positions.append(player.global_position + Vector2.from_angle(out_ang) * (orbit_r + 34.0))

	for orb_pos in _orbit_positions:
		var hits: Array[Enemy] = enemy_manager.get_enemies_in_radius(orb_pos, SHIELD_ORB_RADIUS)
		for enemy in hits:
			var eid: int = enemy.get_instance_id()
			if _orbit_hit_cooldowns.has(eid):
				continue
			_orbit_hit_cooldowns[eid] = hit_cd
			shield_hit.emit()
			var push_dir: Vector2 = (enemy.global_position - player.global_position).normalized()
			enemy_manager.damage_enemy(enemy, dmg, push_dir * 110.0, vfx)
		if boss_manager != null and not _orbit_hit_cooldowns.has(-99):
			if boss_manager.damage_bosses_in_radius(orb_pos, SHIELD_ORB_RADIUS, dmg, vfx):
				_orbit_hit_cooldowns[-99] = hit_cd
				shield_hit.emit()
		if arena_props != null:
			arena_props.damage_crates_in_radius(orb_pos, SHIELD_ORB_RADIUS, dmg * delta * 3.0, vfx)


func _step_pulse(
	delta: float,
	player: Player,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps,
	boss_manager: BossManager
) -> void:
	var cfg: Dictionary = weapon_configs["pulse"] as Dictionary
	var st: Dictionary = weapon_states["pulse"] as Dictionary
	var evolved: bool = bool(st.get("evolved", false))
	var max_r: float = float(cfg.get("base_radius", 78.0)) * float(st["radius_mult"]) * (1.42 if evolved else 1.0)
	var duration: float = float(cfg.get("pulse_duration", 0.3))
	var dmg: float = float(cfg.get("base_damage", 25.0)) * player.global_damage_multiplier * float(st["damage_mult"])
	if evolved:
		dmg *= 1.65

	if _pulse_active:
		_pulse_elapsed += delta
		_pulse_origin = player.global_position
		var progress: float = clampf(_pulse_elapsed / maxf(0.05, duration), 0.0, 1.0)
		_pulse_visual_radius = max_r * progress
		_pulse_evolved_visual = evolved

		var hits: Array[Enemy] = enemy_manager.get_enemies_in_radius(_pulse_origin, _pulse_visual_radius)
		for enemy in hits:
			var eid: int = enemy.get_instance_id()
			if _pulse_hit_ids.has(eid):
				continue
			_pulse_hit_ids[eid] = true
			var push_dir: Vector2 = (enemy.global_position - _pulse_origin).normalized()
			enemy_manager.damage_enemy(enemy, dmg, push_dir * 155.0, vfx)

		if boss_manager != null and not _pulse_hit_ids.has(-99):
			if boss_manager.damage_bosses_in_radius(_pulse_origin, _pulse_visual_radius, dmg, vfx):
				_pulse_hit_ids[-99] = true

		if progress >= 1.0:
			if arena_props != null:
				arena_props.damage_crates_in_radius(_pulse_origin, max_r, dmg, vfx)
			_pulse_active = false
			_pulse_visual_radius = 0.0
	else:
		st["cooldown_timer"] = float(st["cooldown_timer"]) + delta
		var cd: float = float(cfg.get("base_cooldown", 3.0)) * float(st["cooldown_mult"]) * (0.78 if evolved else 1.0)
		if float(st["cooldown_timer"]) >= cd:
			st["cooldown_timer"] = 0.0
			_pulse_active = true
			_pulse_elapsed = 0.0
			_pulse_visual_radius = 0.0
			_pulse_origin = player.global_position
			_pulse_hit_ids.clear()
			weapon_fired.emit("pulse")


func _step_codespray(
	delta: float,
	player: Player,
	enemy_manager: EnemyManager,
	boss_manager: BossManager,
	arena_props: ArenaProps = null
) -> void:
	var cfg: Dictionary = weapon_configs["codespray"] as Dictionary
	var st: Dictionary = weapon_states["codespray"] as Dictionary
	var evolved: bool = bool(st.get("evolved", false))
	st["cooldown_timer"] = float(st["cooldown_timer"]) + delta
	var cd: float = float(cfg.get("base_cooldown", 1.0)) * float(st["cooldown_mult"]) * (0.72 if evolved else 1.0)
	if float(st["cooldown_timer"]) < cd:
		return

	var max_range: float = float(st["range"]) * (1.28 if evolved else 1.0)
	var closest_pos: Vector2 = WeaponSpecials.find_target_pos(
		player.global_position, enemy_manager, boss_manager, max_range, arena_props, max_range
	)
	if closest_pos == Vector2.INF:
		return

	st["cooldown_timer"] = 0.0
	weapon_fired.emit("codespray")
	var aim_angle: float = (closest_pos - player.global_position).angle()
	var count: int = int(st["projectile_count"]) + (4 if evolved else 0)
	var spread_deg: float = float(st["spread_deg"]) * (1.2 if evolved else 1.0)
	if bool(st.get("double_barrel", false)):
		count += 6
		spread_deg *= 0.88
	var spread_rad: float = deg_to_rad(spread_deg)
	var start_angle: float = aim_angle - spread_rad * 0.5
	var dmg: float = float(cfg.get("base_damage", 6.0)) * player.global_damage_multiplier * float(st["damage_mult"])
	if evolved:
		dmg *= 1.45
	var spd: float = float(cfg.get("base_projectile_speed", 420.0))
	var col := Color("#7ef7ff") if evolved else Color(str(cfg.get("color", "#00bfff")))

	for i in range(count):
		var frac: float = (float(i) / float(maxi(1, count - 1))) if count > 1 else 0.5
		var ang: float = start_angle + spread_rad * frac
		_projectiles.append({
			"pos": player.global_position,
			"vel": Vector2.from_angle(ang) * spd,
			"speed": spd,
			"damage": dmg,
			"radius": 4.5 if evolved else 3.5,
			"color": col,
			"homing": false,
			"turn_rate": 0.0,
			"max_range": max_range,
			"traveled": 0.0,
			"age": 0.0,
			"knockback": 55.0,
			"pierce": 2 if evolved else 1,
			"hit_ids": {},
		})


func _step_projectiles(
	delta: float,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps,
	boss_manager: BossManager
) -> void:
	var i: int = _projectiles.size() - 1
	while i >= 0:
		var p: Dictionary = _projectiles[i]
		var pos: Vector2 = p["pos"] as Vector2
		var vel: Vector2 = p["vel"] as Vector2
		var spd: float = float(p["speed"])

		if bool(p["homing"]) and float(p["age"]) >= float(p.get("homing_delay", 0.0)):
			var target_pos: Vector2 = WeaponSpecials.find_target_pos(
				pos, enemy_manager, boss_manager, INF, arena_props
			)
			if target_pos != Vector2.INF:
				var desired: float = (target_pos - pos).angle()
				var current: float = vel.angle()
				var diff: float = wrapf(desired - current, -PI, PI)
				var max_turn: float = float(p["turn_rate"]) * delta
				vel = Vector2.from_angle(current + clampf(diff, -max_turn, max_turn)) * spd
				p["vel"] = vel

		var step_vec: Vector2 = vel * delta
		pos += step_vec
		p["pos"] = pos
		p["age"] = float(p["age"]) + delta
		p["traveled"] = float(p["traveled"]) + step_vec.length()

		var consumed: bool = _check_projectile_hits(p, pos, vel, enemy_manager, vfx, arena_props, boss_manager)
		var max_r: float = float(p["max_range"])
		var out_of_range: bool = max_r > 0.0 and float(p["traveled"]) >= max_r
		if consumed or out_of_range or float(p["age"]) >= PROJECTILE_MAX_LIFETIME:
			_projectiles.remove_at(i)
		i -= 1


func _check_projectile_hits(
	p: Dictionary,
	pos: Vector2,
	vel: Vector2,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps,
	boss_manager: BossManager
) -> bool:
	var hit_ids: Dictionary = p["hit_ids"] as Dictionary
	var rad: float = float(p["radius"])
	var dmg: float = float(p["damage"])
	var hits: Array[Enemy] = enemy_manager.get_enemies_in_radius(pos, rad)
	for victim in hits:
		var eid: int = victim.get_instance_id()
		if hit_ids.has(eid):
			continue
		hit_ids[eid] = true
		enemy_manager.damage_enemy(victim, dmg, vel.normalized() * float(p["knockback"]), vfx)
		p["pierce"] = int(p["pierce"]) - 1
		if int(p["pierce"]) <= 0:
			return true

	if boss_manager != null and not hit_ids.has(-99):
		if boss_manager.damage_bosses_in_radius(pos, rad, dmg, vfx):
			hit_ids[-99] = true
			p["pierce"] = int(p["pierce"]) - 1
			if int(p["pierce"]) <= 0:
				return true

	if arena_props != null and arena_props.damage_crates_in_radius(pos, rad, dmg, vfx):
		p["pierce"] = int(p["pierce"]) - 1
		if int(p["pierce"]) <= 0:
			return true

	return false


func _draw() -> void:
	_specials.draw_all(self)

	# Automated Linter AoE pulse ring
	if _pulse_active and _pulse_visual_radius > 0.0:
		var pulse_cfg: Dictionary = weapon_configs.get("pulse", {}) as Dictionary
		var p_col := Color(str(pulse_cfg.get("color", "#ff33cc")))
		draw_circle(_pulse_origin, _pulse_visual_radius, Color(p_col.r, p_col.g, p_col.b, 0.16))
		draw_arc(_pulse_origin, _pulse_visual_radius, 0.0, TAU, 36, Color(p_col.r, p_col.g, p_col.b, 0.85), 2.5)
		if _pulse_evolved_visual:
			draw_arc(_pulse_origin, _pulse_visual_radius * 0.72, 0.0, TAU, 32, Color(1.0, 0.9, 0.25, 0.75), 2.0)

	# CSS Flexbox Shield orbs + glowing orbit tether
	if not _orbit_positions.is_empty():
		var orb_cfg: Dictionary = weapon_configs.get("orbiting", {}) as Dictionary
		var o_col := Color(str(orb_cfg.get("color", "#7fd8ff")))
		if _orbit_positions.size() >= 2:
			for idx in range(_orbit_positions.size()):
				var next_idx: int = (idx + 1) % _orbit_positions.size()
				if _orbit_positions[idx].distance_squared_to(_orbit_positions[next_idx]) < 26000.0:
					draw_line(_orbit_positions[idx], _orbit_positions[next_idx], Color(o_col.r, o_col.g, o_col.b, 0.22), 1.5)
		for orb_pos in _orbit_positions:
			if _tex_flexbox_orb != null:
				draw_texture_rect(_tex_flexbox_orb, Rect2(orb_pos - Vector2(9.0, 9.0), Vector2(18.0, 18.0)), false)
			else:
				draw_circle(orb_pos, SHIELD_ORB_RADIUS, o_col)

	# Stack Tracer bolts & Code Spray pellets + neon velocity streaks
	for p in _projectiles:
		var pos: Vector2 = p["pos"] as Vector2
		var vel: Vector2 = p["vel"] as Vector2
		var is_homing: bool = bool(p["homing"])
		var streak_col: Color = p["color"] as Color
		var back_dir: Vector2 = -vel.normalized() if vel.length_squared() > 1.0 else Vector2.LEFT
		var streak_len: float = 16.0 if is_homing else 10.0
		draw_line(pos, pos + back_dir * streak_len, Color(streak_col.r, streak_col.g, streak_col.b, 0.45), 2.0)
		var tex: Texture2D = _tex_tracer if is_homing else _tex_codespray
		if tex != null:
			var sz: float = 16.0 if int(p["pierce"]) > 1 else (14.0 if is_homing else 10.0)
			draw_set_transform(pos, vel.angle(), Vector2.ONE)
			draw_texture_rect(tex, Rect2(-sz * 0.5, -sz * 0.5, sz, sz), false)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		else:
			draw_circle(pos, float(p["radius"]), p["color"] as Color)


func get_glow_points() -> Array[Dictionary]:
	var pts: Array[Dictionary] = []
	for orb_pos in _orbit_positions:
		pts.append({"pos": orb_pos, "radius": 28.0, "color": Color("#7fd8ff"), "alpha": 0.45})
	if _pulse_active and _pulse_visual_radius > 0.0:
		var pulse_col := Color("#ffe600") if _pulse_evolved_visual else Color("#ff33cc")
		pts.append({"pos": _pulse_origin, "radius": _pulse_visual_radius * 1.28, "color": pulse_col, "alpha": 0.34})
	for p in _projectiles:
		pts.append({
			"pos": p["pos"] as Vector2,
			"radius": 26.0 if bool(p["homing"]) else 18.0,
			"color": p["color"] as Color,
			"alpha": 0.44,
		})
	_specials.append_glow_points(pts)
	return pts
