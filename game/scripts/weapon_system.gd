class_name WeaponSystem
extends Node2D
## Runs all 4 core auto-firing weapons with 32x32 neon pixel projectiles and SFX signals.

signal weapon_fired(weapon_id: String)
signal shield_hit

const SHIELD_ORB_RADIUS: float = 8.0
const PROJECTILE_MAX_LIFETIME: float = 4.0

var max_active_weapons: int = 4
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

var _tex_tracer: Texture2D = null
var _tex_codespray: Texture2D = null
var _tex_flexbox_orb: Texture2D = null


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	_tex_tracer = SpriteCache.get_tex("res://assets/sprites/proj_tracer.png")
	_tex_codespray = SpriteCache.get_tex("res://assets/sprites/proj_codespray.png")
	_tex_flexbox_orb = SpriteCache.get_tex("res://assets/sprites/orb_flexbox.png")


func configure(weapons_json: Dictionary) -> void:
	max_active_weapons = int(weapons_json.get("max_active_weapons", 4))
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
	unlock_weapon("homing")
	queue_redraw()


func unlock_weapon(weapon_id: String) -> bool:
	if has_weapon(weapon_id):
		return false
	if active_weapons.size() >= max_active_weapons:
		return false
	if not weapon_configs.has(weapon_id):
		return false

	var cfg: Dictionary = weapon_configs[weapon_id] as Dictionary
	active_weapons.append(weapon_id)
	weapon_states[weapon_id] = _build_initial_state(weapon_id, cfg)
	return true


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
	}
	for w_id in active_weapons:
		var st: Dictionary = weapon_states[w_id] as Dictionary
		var tag: String = str(short_names.get(w_id, w_id.to_upper()))
		parts.append("%s Lv%d" % [tag, int(st.get("level", 1))])
	return " | ".join(parts)


func step_weapons(
	delta: float,
	player: Player,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps = null
) -> void:
	if has_weapon("homing"):
		_step_homing(delta, player, enemy_manager)
	if has_weapon("orbiting"):
		_step_orbiting(delta, player, enemy_manager, vfx, arena_props)
	if has_weapon("pulse"):
		_step_pulse(delta, player, enemy_manager, vfx, arena_props)
	if has_weapon("codespray"):
		_step_codespray(delta, player, enemy_manager)

	_step_projectiles(delta, enemy_manager, vfx, arena_props)
	queue_redraw()


func _build_initial_state(weapon_id: String, cfg: Dictionary) -> Dictionary:
	var base: Dictionary = {
		"level": 1,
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
	return base


func _step_homing(delta: float, player: Player, enemy_manager: EnemyManager) -> void:
	var cfg: Dictionary = weapon_configs["homing"] as Dictionary
	var st: Dictionary = weapon_states["homing"] as Dictionary
	st["cooldown_timer"] = float(st["cooldown_timer"]) + delta
	var cd: float = float(cfg.get("base_cooldown", 0.5)) * float(st["cooldown_mult"])
	if float(st["cooldown_timer"]) < cd:
		return

	var target: Enemy = enemy_manager.find_closest_enemy(player.global_position)
	if target == null:
		return

	st["cooldown_timer"] = 0.0
	weapon_fired.emit("homing")
	var base_angle: float = (target.global_position - player.global_position).angle()
	var count: int = int(st["projectile_count"])
	var step_rad: float = deg_to_rad(float(cfg.get("spread_angle_deg", 10.0))) if count > 1 else 0.0
	var start_angle: float = base_angle - step_rad * float(count - 1) * 0.5
	var dmg: float = float(cfg.get("base_damage", 10.0)) * player.global_damage_multiplier * float(st["damage_mult"])
	var spd: float = float(st["projectile_speed"])
	var turn_rate: float = float(cfg.get("turn_rate_rad", 6.5))
	var col := Color(str(cfg.get("color", "#ffe600")))

	for i in range(count):
		var ang: float = start_angle + float(i) * step_rad
		_projectiles.append({
			"pos": player.global_position,
			"vel": Vector2.from_angle(ang) * spd,
			"speed": spd,
			"damage": dmg,
			"radius": 4.5,
			"color": col,
			"homing": true,
			"turn_rate": turn_rate,
			"max_range": 0.0,
			"traveled": 0.0,
			"age": 0.0,
			"knockback": 75.0,
		})


func _step_orbiting(
	delta: float,
	player: Player,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps = null
) -> void:
	var cfg: Dictionary = weapon_configs["orbiting"] as Dictionary
	var st: Dictionary = weapon_states["orbiting"] as Dictionary
	var orb_count: int = int(st["orb_count"])
	_orbit_positions.clear()
	if orb_count <= 0:
		return

	var orbit_speed: float = float(cfg.get("base_orbit_speed_rad", 3.0)) * float(st["orbit_speed_mult"])
	_orbit_angle = fmod(_orbit_angle + orbit_speed * delta, TAU)
	var orbit_r: float = float(st["orbit_radius"])
	var dmg: float = float(cfg.get("base_damage", 15.0)) * player.global_damage_multiplier * float(st["damage_mult"])
	var hit_cd: float = float(cfg.get("hit_cooldown", 0.5))

	# Tick down per-enemy shield hit cooldowns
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
		var orb_pos: Vector2 = player.global_position + Vector2.from_angle(ang) * orbit_r
		_orbit_positions.append(orb_pos)

		var hits: Array[Enemy] = enemy_manager.get_enemies_in_radius(orb_pos, SHIELD_ORB_RADIUS)
		for enemy in hits:
			var eid: int = enemy.get_instance_id()
			if _orbit_hit_cooldowns.has(eid):
				continue
			_orbit_hit_cooldowns[eid] = hit_cd
			shield_hit.emit()
			var push_dir: Vector2 = (enemy.global_position - player.global_position).normalized()
			enemy_manager.damage_enemy(enemy, dmg, push_dir * 110.0, vfx)

		if arena_props != null:
			arena_props.damage_crates_in_radius(orb_pos, SHIELD_ORB_RADIUS, dmg * delta * 3.0, vfx)


func _step_pulse(
	delta: float,
	player: Player,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps = null
) -> void:
	var cfg: Dictionary = weapon_configs["pulse"] as Dictionary
	var st: Dictionary = weapon_states["pulse"] as Dictionary
	var max_r: float = float(cfg.get("base_radius", 78.0)) * float(st["radius_mult"])
	var duration: float = float(cfg.get("pulse_duration", 0.3))
	var dmg: float = float(cfg.get("base_damage", 25.0)) * player.global_damage_multiplier * float(st["damage_mult"])

	if _pulse_active:
		_pulse_elapsed += delta
		_pulse_origin = player.global_position
		var progress: float = clampf(_pulse_elapsed / maxf(0.05, duration), 0.0, 1.0)
		_pulse_visual_radius = max_r * progress

		var hits: Array[Enemy] = enemy_manager.get_enemies_in_radius(_pulse_origin, _pulse_visual_radius)
		for enemy in hits:
			var eid: int = enemy.get_instance_id()
			if _pulse_hit_ids.has(eid):
				continue
			_pulse_hit_ids[eid] = true
			var push_dir: Vector2 = (enemy.global_position - _pulse_origin).normalized()
			enemy_manager.damage_enemy(enemy, dmg, push_dir * 155.0, vfx)

		if progress >= 1.0:
			if arena_props != null:
				arena_props.damage_crates_in_radius(_pulse_origin, max_r, dmg, vfx)
			_pulse_active = false
			_pulse_visual_radius = 0.0
	else:
		st["cooldown_timer"] = float(st["cooldown_timer"]) + delta
		var cd: float = float(cfg.get("base_cooldown", 3.0)) * float(st["cooldown_mult"])
		if float(st["cooldown_timer"]) >= cd:
			st["cooldown_timer"] = 0.0
			_pulse_active = true
			_pulse_elapsed = 0.0
			_pulse_visual_radius = 0.0
			_pulse_origin = player.global_position
			_pulse_hit_ids.clear()
			weapon_fired.emit("pulse")


func _step_codespray(delta: float, player: Player, enemy_manager: EnemyManager) -> void:
	var cfg: Dictionary = weapon_configs["codespray"] as Dictionary
	var st: Dictionary = weapon_states["codespray"] as Dictionary
	st["cooldown_timer"] = float(st["cooldown_timer"]) + delta
	var cd: float = float(cfg.get("base_cooldown", 1.0)) * float(st["cooldown_mult"])
	if float(st["cooldown_timer"]) < cd:
		return

	var max_range: float = float(st["range"])
	var closest: Enemy = enemy_manager.find_closest_enemy(player.global_position, max_range)
	if closest == null:
		return

	st["cooldown_timer"] = 0.0
	weapon_fired.emit("codespray")
	var aim_angle: float = (closest.global_position - player.global_position).angle()
	var count: int = int(st["projectile_count"])
	if bool(st.get("double_barrel", false)):
		count *= 2
	var spread_rad: float = deg_to_rad(float(st["spread_deg"]))
	var start_angle: float = aim_angle - spread_rad * 0.5
	var dmg: float = float(cfg.get("base_damage", 6.0)) * player.global_damage_multiplier * float(st["damage_mult"])
	var spd: float = float(cfg.get("base_projectile_speed", 420.0))
	var col := Color(str(cfg.get("color", "#00bfff")))

	for i in range(count):
		var frac: float = (float(i) / float(maxi(1, count - 1))) if count > 1 else 0.5
		var ang: float = start_angle + spread_rad * frac
		_projectiles.append({
			"pos": player.global_position,
			"vel": Vector2.from_angle(ang) * spd,
			"speed": spd,
			"damage": dmg,
			"radius": 3.5,
			"color": col,
			"homing": false,
			"turn_rate": 0.0,
			"max_range": max_range,
			"traveled": 0.0,
			"age": 0.0,
			"knockback": 55.0,
		})


func _step_projectiles(
	delta: float,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_props: ArenaProps = null
) -> void:
	var i: int = _projectiles.size() - 1
	while i >= 0:
		var p: Dictionary = _projectiles[i]
		var pos: Vector2 = p["pos"] as Vector2
		var vel: Vector2 = p["vel"] as Vector2
		var spd: float = float(p["speed"])

		if bool(p["homing"]):
			var target: Enemy = enemy_manager.find_closest_enemy(pos)
			if target != null:
				var desired: float = (target.global_position - pos).angle()
				var current: float = vel.angle()
				var diff: float = wrapf(desired - current, -PI, PI)
				var max_turn: float = float(p["turn_rate"]) * delta
				var new_angle: float = current + clampf(diff, -max_turn, max_turn)
				vel = Vector2.from_angle(new_angle) * spd
				p["vel"] = vel

		var step_vec: Vector2 = vel * delta
		pos += step_vec
		p["pos"] = pos
		p["age"] = float(p["age"]) + delta
		p["traveled"] = float(p["traveled"]) + step_vec.length()

		var hit_enemy: bool = false
		var hits: Array[Enemy] = enemy_manager.get_enemies_in_radius(pos, float(p["radius"]))
		if not hits.is_empty():
			var victim: Enemy = hits[0]
			var kb: Vector2 = vel.normalized() * float(p["knockback"])
			enemy_manager.damage_enemy(victim, float(p["damage"]), kb, vfx)
			hit_enemy = true
		elif arena_props != null:
			if arena_props.damage_crates_in_radius(pos, float(p["radius"]), float(p["damage"]), vfx):
				hit_enemy = true

		var max_r: float = float(p["max_range"])
		var out_of_range: bool = max_r > 0.0 and float(p["traveled"]) >= max_r
		if hit_enemy or out_of_range or float(p["age"]) >= PROJECTILE_MAX_LIFETIME:
			_projectiles.remove_at(i)
		i -= 1


func _draw() -> void:
	# Automated Linter AoE pulse ring
	if _pulse_active and _pulse_visual_radius > 0.0:
		var pulse_cfg: Dictionary = weapon_configs.get("pulse", {}) as Dictionary
		var p_col := Color(str(pulse_cfg.get("color", "#ff33cc")))
		var fill_col := Color(p_col.r, p_col.g, p_col.b, 0.16)
		var ring_col := Color(p_col.r, p_col.g, p_col.b, 0.85)
		draw_circle(_pulse_origin, _pulse_visual_radius, fill_col)
		draw_arc(_pulse_origin, _pulse_visual_radius, 0.0, TAU, 36, ring_col, 2.5)

	# CSS Flexbox Shield orbs
	if not _orbit_positions.is_empty():
		var orb_cfg: Dictionary = weapon_configs.get("orbiting", {}) as Dictionary
		var o_col := Color(str(orb_cfg.get("color", "#7fd8ff")))
		for orb_pos in _orbit_positions:
			if _tex_flexbox_orb != null:
				draw_texture_rect(_tex_flexbox_orb, Rect2(orb_pos - Vector2(9.0, 9.0), Vector2(18.0, 18.0)), false)
			else:
				draw_circle(orb_pos, SHIELD_ORB_RADIUS, o_col)

	# Stack Tracer bolts & Code Spray pellets
	for p in _projectiles:
		var pos: Vector2 = p["pos"] as Vector2
		var vel: Vector2 = p["vel"] as Vector2
		var is_homing: bool = bool(p["homing"])
		var tex: Texture2D = _tex_tracer if is_homing else _tex_codespray
		if tex != null:
			var sz: float = 14.0 if is_homing else 10.0
			draw_set_transform(pos, vel.angle(), Vector2.ONE)
			draw_texture_rect(tex, Rect2(-sz * 0.5, -sz * 0.5, sz, sz), false)
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		else:
			var r: float = float(p["radius"])
			draw_circle(pos, r, p["color"] as Color)
