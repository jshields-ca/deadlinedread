class_name EnemyManager
extends Node2D
## Manages spawning, spatial-hash horde separation, combat queries, and enemy lifecycle.

signal enemy_killed(enemy_pos: Vector2, xp_value: float, enemy_id: String, color: Color)
signal enemy_damaged(enemy_pos: Vector2, amount: float)
signal scope_creep_split(pos: Vector2)
signal buffer_overflow_burst(pos: Vector2)
signal wave_changed(wave_name: String, burst_event: String)

const CELL_SIZE: float = 48.0
const SEPARATION_STRENGTH: float = 120.0
const BASE_XP_ORB_VALUE: float = 10.0
const MAX_ACTIVE_ENEMIES: int = 320

var enemies: Array[Enemy] = []
var _enemy_table: Dictionary = {}
var _wave_director := WaveDirector.new()
var _tank_max_active: int = 10
var _tank_guarantee_interval: float = 45.0
var _spawn_timer: float = 0.0
var _time_since_last_tank: float = 0.0
var _spatial_grid: Dictionary = {}
var _current_scaling: Dictionary = {"hp_mult": 1.0, "dmg_mult": 1.0, "xp_mult": 1.0}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE


func configure(enemies_json: Dictionary) -> void:
	_enemy_table = enemies_json.get("enemies", {}) as Dictionary
	_tank_max_active = int(enemies_json.get("tank_max_active", 10))
	_tank_guarantee_interval = float(enemies_json.get("tank_guarantee_interval_sec", 45.0))


func configure_waves(waves_json: Dictionary) -> void:
	_wave_director.configure(waves_json)


func reset() -> void:
	for enemy in enemies:
		if is_instance_valid(enemy):
			enemy.queue_free()
	enemies.clear()
	_spatial_grid.clear()
	_wave_director.reset()
	_spawn_timer = 0.0
	_time_since_last_tank = 0.0
	_current_scaling = {"hp_mult": 1.0, "dmg_mult": 1.0, "xp_mult": 1.0}


func step_enemies(
	delta: float,
	elapsed_time: float,
	player: Player,
	visible_half_extents: Vector2,
	arena_half_size: Vector2,
	arena_props: ArenaProps = null,
	vfx: VfxManager = null
) -> void:
	var wave_event: Dictionary = _wave_director.update(elapsed_time)
	_current_scaling = _wave_director.get_scaling(elapsed_time)
	if bool(wave_event.get("changed", false)):
		var wave_name: String = str(wave_event.get("name", ""))
		var burst_ev: String = str(wave_event.get("burst_event", ""))
		wave_changed.emit(wave_name, burst_ev)
		_trigger_burst_event(burst_ev, player.global_position, visible_half_extents, arena_half_size)

	_step_spawner(delta, elapsed_time, player, visible_half_extents, arena_half_size)
	_rebuild_spatial_grid()
	_apply_feature_request_auras()

	var timed_splits: Array[Enemy] = []
	var barrier_hits: Array[Enemy] = []
	for enemy in enemies:
		if not is_instance_valid(enemy):
			continue
		var sep: Vector2 = _compute_separation(enemy)
		if arena_props != null:
			var to_p: Vector2 = player.global_position - enemy.global_position
			var to_dir: Vector2 = to_p.normalized() if to_p.length_squared() > 0.01 else Vector2.ZERO
			sep += arena_props.compute_avoidance(enemy.global_position, enemy.radius, to_dir, enemy.get_instance_id())
		var should_split: bool = enemy.step_movement(delta, player.global_position, sep)
		if arena_props != null:
			enemy.global_position = arena_props.resolve_circle_collision(enemy.global_position, enemy.radius)
		enemy.global_position = Vector2(
			clampf(enemy.global_position.x, -arena_half_size.x, arena_half_size.x),
			clampf(enemy.global_position.y, -arena_half_size.y, arena_half_size.y)
		)
		if should_split:
			timed_splits.append(enemy)

		# Under Construction barrier bump or standard contact damage
		if player.construction_timer > 0.0:
			var bar_r: float = enemy.radius + 40.0
			if enemy.global_position.distance_squared_to(player.global_position) < bar_r * bar_r:
				if enemy.knockback_vel.length_squared() < 4000.0:
					barrier_hits.append(enemy)
		else:
			var hit_dist: float = enemy.radius + player.hit_radius
			if enemy.global_position.distance_squared_to(player.global_position) < hit_dist * hit_dist:
				player.take_damage(enemy.contact_damage)

	for b_enemy in barrier_hits:
		if is_instance_valid(b_enemy):
			var push: Vector2 = (b_enemy.global_position - player.global_position).normalized()
			damage_enemy(b_enemy, 28.0, push * 250.0, vfx)

	for blob in timed_splits:
		if is_instance_valid(blob) and not blob.has_split:
			_trigger_scope_creep_split(blob, false)


func spawn_enemy_at(type_id: String, pos: Vector2) -> Enemy:
	if enemies.size() >= MAX_ACTIVE_ENEMIES:
		return null
	return _spawn_single(type_id, pos)


func damage_all_on_screen(
	center: Vector2,
	half_extents: Vector2,
	amount: float,
	vfx: VfxManager
) -> int:
	## Damages every enemy visible on screen (used by the rm -rf Purge powerup); returns kill count.
	var margin: float = 32.0
	var targets: Array[Enemy] = []
	for enemy in enemies:
		if not is_instance_valid(enemy):
			continue
		var dx: float = absf(enemy.global_position.x - center.x)
		var dy: float = absf(enemy.global_position.y - center.y)
		if dx <= half_extents.x + margin and dy <= half_extents.y + margin:
			targets.append(enemy)

	var killed_count: int = 0
	for enemy in targets:
		if is_instance_valid(enemy):
			if damage_enemy(enemy, amount, Vector2.ZERO, vfx):
				killed_count += 1
	return killed_count


func damage_enemy(enemy: Enemy, amount: float, knockback: Vector2, vfx: VfxManager) -> bool:
	## Applies damage to an enemy, handles splits/overflows/kills, returns true if enemy died.
	if not is_instance_valid(enemy):
		return false

	var res: Dictionary = enemy.apply_damage(amount, knockback)
	if vfx != null:
		vfx.add_hit_sparks(enemy.global_position, enemy.base_color)
		vfx.add_damage_number(enemy.global_position, amount, Color.WHITE)
	enemy_damaged.emit(enemy.global_position, amount)

	var overflow_burst: int = int(res.get("overflow_burst", 0))
	if overflow_burst > 0:
		buffer_overflow_burst.emit(enemy.global_position)
		_spawn_overflow_fragments(enemy, overflow_burst)

	if bool(res.get("should_split", false)):
		_trigger_scope_creep_split(enemy, true)
		return true

	if bool(res.get("killed", false)):
		_remove_and_reward_enemy(enemy, vfx)
		return true

	return false


func find_closest_enemy(origin: Vector2, max_range: float = INF) -> Enemy:
	var best: Enemy = null
	var best_sq: float = max_range * max_range if max_range < INF else INF
	for enemy in enemies:
		if not is_instance_valid(enemy):
			continue
		var d_sq: float = origin.distance_squared_to(enemy.global_position)
		if d_sq < best_sq:
			best_sq = d_sq
			best = enemy
	return best


func get_enemies_in_radius(center: Vector2, radius: float) -> Array[Enemy]:
	var found: Array[Enemy] = []
	var min_cx: int = int(floor((center.x - radius) / CELL_SIZE))
	var max_cx: int = int(floor((center.x + radius) / CELL_SIZE))
	var min_cy: int = int(floor((center.y - radius) / CELL_SIZE))
	var max_cy: int = int(floor((center.y + radius) / CELL_SIZE))

	for cx in range(min_cx, max_cx + 1):
		for cy in range(min_cy, max_cy + 1):
			var key := Vector2i(cx, cy)
			if not _spatial_grid.has(key):
				continue
			var bucket: Array = _spatial_grid[key] as Array
			for item in bucket:
				var enemy: Enemy = item as Enemy
				if not is_instance_valid(enemy):
					continue
				var total_r: float = radius + enemy.radius
				if center.distance_squared_to(enemy.global_position) <= total_r * total_r:
					found.append(enemy)
	return found


func _step_spawner(
	delta: float,
	elapsed_time: float,
	player: Player,
	visible_half_extents: Vector2,
	arena_half_size: Vector2
) -> void:
	_time_since_last_tank += delta
	_spawn_timer += delta
	var spawn_interval: float = _wave_director.get_spawn_interval(elapsed_time)
	if _spawn_timer < spawn_interval:
		return
	_spawn_timer -= spawn_interval

	if enemies.size() >= MAX_ACTIVE_ENEMIES:
		return

	var origin: Vector2 = _pick_offscreen_spawn_pos(player.global_position, visible_half_extents, arena_half_size)
	var tank_count: int = _count_type("tank")

	# Working Tank guarantee timer once past the opening minute
	if elapsed_time >= 60.0 and tank_count < _tank_max_active and _time_since_last_tank >= _tank_guarantee_interval:
		_time_since_last_tank = 0.0
		_spawn_single("tank", origin)
		return

	var spawn_type: String = _wave_director.pick_weighted_enemy(tank_count, _tank_max_active)
	if spawn_type == "tank":
		_time_since_last_tank = 0.0

	var p_level: int = player.level
	var spawn_count: int = 1
	if spawn_type == "creep":
		spawn_count = randi_range(2, 4) + (p_level / 7)
	elif spawn_type == "standard":
		spawn_count = 1 + (p_level / 10)

	var mutated_chance: float = minf(0.10 + float(p_level) * 0.015, 0.50)
	for _i in range(spawn_count):
		if enemies.size() >= MAX_ACTIVE_ENEMIES:
			break
		var offset := Vector2(randf_range(-18.0, 18.0), randf_range(-18.0, 18.0)) if spawn_count > 1 else Vector2.ZERO
		var final_type: String = spawn_type
		if spawn_type == "standard" and randf() < mutated_chance:
			final_type = "mutated"
		_spawn_single(final_type, origin + offset)


func _apply_feature_request_auras() -> void:
	var emitters: Array[Enemy] = []
	for enemy in enemies:
		if not is_instance_valid(enemy):
			continue
		enemy.speed_boost_mult = 1.0
		if enemy.aura_radius > 0.0:
			emitters.append(enemy)

	if emitters.is_empty():
		return

	for emitter in emitters:
		var boosted: Array[Enemy] = get_enemies_in_radius(emitter.global_position, emitter.aura_radius)
		for target in boosted:
			if target != emitter and is_instance_valid(target):
				target.speed_boost_mult = maxf(target.speed_boost_mult, emitter.aura_speed_mult)


func _trigger_burst_event(
	burst_event: String,
	player_pos: Vector2,
	visible_half_extents: Vector2,
	arena_half_size: Vector2
) -> void:
	if burst_event.is_empty():
		return
	var ring_r: float = maxf(visible_half_extents.x, visible_half_extents.y) + 46.0
	match burst_event:
		"creep_ring":
			_spawn_ring("creep", 14, player_pos, ring_r, arena_half_size)
		"req_squad":
			_spawn_ring("feature_request", 3, player_pos, ring_r, arena_half_size)
			_spawn_ring("standard", 9, player_pos, ring_r + 24.0, arena_half_size)
		"scope_encirclement":
			_spawn_ring("scope_creep_large", 6, player_pos, ring_r, arena_half_size)
		"overflow_rush":
			_spawn_ring("buffer_overflow", 4, player_pos, ring_r, arena_half_size)
			_spawn_ring("feature_request", 2, player_pos, ring_r + 16.0, arena_half_size)


func _spawn_ring(
	type_id: String,
	count: int,
	center: Vector2,
	ring_radius: float,
	arena_half_size: Vector2
) -> void:
	for i in range(count):
		if enemies.size() >= MAX_ACTIVE_ENEMIES:
			break
		var ang: float = (float(i) / float(maxi(1, count))) * TAU + randf_range(-0.1, 0.1)
		var raw: Vector2 = center + Vector2.from_angle(ang) * ring_radius
		var clamped := Vector2(
			clampf(raw.x, -arena_half_size.x + 20.0, arena_half_size.x - 20.0),
			clampf(raw.y, -arena_half_size.y + 20.0, arena_half_size.y - 20.0)
		)
		_spawn_single(type_id, clamped)


func _spawn_single(type_id: String, pos: Vector2) -> Enemy:
	var stats: Dictionary = _enemy_table.get(type_id, _enemy_table.get("standard", {})) as Dictionary
	var enemy := Enemy.new()
	add_child(enemy)
	enemy.setup(
		type_id,
		stats,
		pos,
		float(_current_scaling.get("hp_mult", 1.0)),
		float(_current_scaling.get("dmg_mult", 1.0)),
		float(_current_scaling.get("xp_mult", 1.0))
	)
	enemies.append(enemy)
	return enemy


func _trigger_scope_creep_split(blob: Enemy, grant_xp: bool) -> void:
	blob.has_split = true
	var pos: Vector2 = blob.global_position
	var child_type: String = blob.splits_into
	var count: int = blob.split_count
	var xp_val: float = BASE_XP_ORB_VALUE * blob.xp_multiplier
	var col: Color = blob.base_color

	var idx: int = enemies.find(blob)
	if idx != -1:
		enemies.remove_at(idx)
	blob.queue_free()

	if grant_xp:
		enemy_killed.emit(pos, xp_val, "scope_creep_split", col)
	scope_creep_split.emit(pos)

	if not child_type.is_empty():
		for _i in range(count):
			if enemies.size() >= MAX_ACTIVE_ENEMIES:
				break
			var spread := Vector2(randf_range(-16.0, 16.0), randf_range(-16.0, 16.0))
			_spawn_single(child_type, pos + spread)


func _spawn_overflow_fragments(parent_enemy: Enemy, count: int) -> void:
	if parent_enemy.overflow_spawn_id.is_empty():
		return
	var dist: float = 18.0 + float(parent_enemy.overflow_count) * 8.0
	for i in range(count):
		if enemies.size() >= MAX_ACTIVE_ENEMIES:
			break
		var ang: float = (float(i) / float(count)) * TAU
		var spawn_pos: Vector2 = parent_enemy.global_position + Vector2.from_angle(ang) * dist
		_spawn_single(parent_enemy.overflow_spawn_id, spawn_pos)


func _remove_and_reward_enemy(enemy: Enemy, vfx: VfxManager) -> void:
	var pos: Vector2 = enemy.global_position
	var xp_val: float = BASE_XP_ORB_VALUE * enemy.xp_multiplier
	var e_id: String = enemy.enemy_id
	var col: Color = enemy.base_color

	if vfx != null:
		if e_id == "tank":
			vfx.add_tank_shockwave(pos, col)
		else:
			vfx.add_death_burst(pos, col)

	var idx: int = enemies.find(enemy)
	if idx != -1:
		enemies.remove_at(idx)
	enemy.queue_free()
	enemy_killed.emit(pos, xp_val, e_id, col)


func _rebuild_spatial_grid() -> void:
	_spatial_grid.clear()
	for enemy in enemies:
		if not is_instance_valid(enemy):
			continue
		var key := Vector2i(
			int(floor(enemy.global_position.x / CELL_SIZE)),
			int(floor(enemy.global_position.y / CELL_SIZE))
		)
		if not _spatial_grid.has(key):
			_spatial_grid[key] = []
		(_spatial_grid[key] as Array).append(enemy)


func _compute_separation(enemy: Enemy) -> Vector2:
	var cx: int = int(floor(enemy.global_position.x / CELL_SIZE))
	var cy: int = int(floor(enemy.global_position.y / CELL_SIZE))
	var push := Vector2.ZERO
	var neighbors_checked: int = 0

	for ox in range(-1, 2):
		for oy in range(-1, 2):
			var key := Vector2i(cx + ox, cy + oy)
			if not _spatial_grid.has(key):
				continue
			var bucket: Array = _spatial_grid[key] as Array
			for item in bucket:
				var other: Enemy = item as Enemy
				if other == enemy or not is_instance_valid(other):
					continue
				var diff: Vector2 = enemy.global_position - other.global_position
				var min_dist: float = enemy.radius + other.radius
				var dist_sq: float = diff.length_squared()
				if dist_sq < min_dist * min_dist:
					var dist: float = sqrt(dist_sq) if dist_sq > 0.001 else 0.01
					var dir: Vector2 = (diff / dist) if dist_sq > 0.001 else Vector2.from_angle(randf() * TAU)
					var overlap: float = (min_dist - dist) / maxf(1.0, min_dist)
					push += dir * overlap * SEPARATION_STRENGTH
					neighbors_checked += 1
					if neighbors_checked >= 8:
						return push
	return push


func _pick_offscreen_spawn_pos(
	player_pos: Vector2,
	visible_half_extents: Vector2,
	arena_half_size: Vector2
) -> Vector2:
	var margin: float = 36.0
	var edge: int = randi_range(0, 3)
	var pos := Vector2.ZERO
	match edge:
		0:
			pos = Vector2(
				player_pos.x + randf_range(-visible_half_extents.x, visible_half_extents.x),
				player_pos.y - visible_half_extents.y - margin
			)
		1:
			pos = Vector2(
				player_pos.x + randf_range(-visible_half_extents.x, visible_half_extents.x),
				player_pos.y + visible_half_extents.y + margin
			)
		2:
			pos = Vector2(
				player_pos.x - visible_half_extents.x - margin,
				player_pos.y + randf_range(-visible_half_extents.y, visible_half_extents.y)
			)
		_:
			pos = Vector2(
				player_pos.x + visible_half_extents.x + margin,
				player_pos.y + randf_range(-visible_half_extents.y, visible_half_extents.y)
			)
	return Vector2(
		clampf(pos.x, -arena_half_size.x + 16.0, arena_half_size.x - 16.0),
		clampf(pos.y, -arena_half_size.y + 16.0, arena_half_size.y - 16.0)
	)


func _count_type(type_id: String) -> int:
	var total: int = 0
	for enemy in enemies:
		if is_instance_valid(enemy) and enemy.enemy_id == type_id:
			total += 1
	return total
