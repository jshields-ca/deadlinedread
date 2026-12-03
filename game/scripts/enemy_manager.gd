class_name EnemyManager
extends Node2D
## Manages spawning, spatial-hash horde separation, combat queries, and enemy lifecycle.

signal enemy_killed(enemy_pos: Vector2, xp_value: float, enemy_id: String, color: Color)
signal enemy_damaged(enemy_pos: Vector2, amount: float)
signal scope_creep_split(pos: Vector2)
signal buffer_overflow_burst(pos: Vector2)

const CELL_SIZE: float = 48.0
const SEPARATION_STRENGTH: float = 120.0
const BASE_XP_ORB_VALUE: float = 10.0
const MAX_ACTIVE_ENEMIES: int = 320

var enemies: Array[Enemy] = []
var _enemy_table: Dictionary = {}
var _tank_max_active: int = 10
var _tank_guarantee_interval: float = 45.0
var _spawn_timer: float = 0.0
var _time_since_last_tank: float = 0.0
var _spatial_grid: Dictionary = {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE


func configure(enemies_json: Dictionary) -> void:
	_enemy_table = enemies_json.get("enemies", {}) as Dictionary
	_tank_max_active = int(enemies_json.get("tank_max_active", 10))
	_tank_guarantee_interval = float(enemies_json.get("tank_guarantee_interval_sec", 45.0))


func reset() -> void:
	for enemy in enemies:
		if is_instance_valid(enemy):
			enemy.queue_free()
	enemies.clear()
	_spatial_grid.clear()
	_spawn_timer = 0.0
	_time_since_last_tank = 0.0


func step_enemies(
	delta: float,
	elapsed_time: float,
	player: Player,
	visible_half_extents: Vector2,
	arena_half_size: Vector2
) -> void:
	_step_spawner(delta, elapsed_time, player, visible_half_extents, arena_half_size)
	_rebuild_spatial_grid()

	var timed_splits: Array[Enemy] = []
	for enemy in enemies:
		if not is_instance_valid(enemy):
			continue
		var sep: Vector2 = _compute_separation(enemy)
		var should_split: bool = enemy.step_movement(delta, player.global_position, sep)
		enemy.global_position = Vector2(
			clampf(enemy.global_position.x, -arena_half_size.x, arena_half_size.x),
			clampf(enemy.global_position.y, -arena_half_size.y, arena_half_size.y)
		)
		if should_split:
			timed_splits.append(enemy)

		# Contact damage check against player
		var hit_dist: float = enemy.radius + player.hit_radius
		if enemy.global_position.distance_squared_to(player.global_position) < hit_dist * hit_dist:
			player.take_damage(enemy.contact_damage)

	for blob in timed_splits:
		if is_instance_valid(blob) and not blob.has_split:
			_trigger_scope_creep_split(blob, false)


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
	var spawn_interval: float = maxf(0.35, 1.0 - elapsed_time * 0.0022)
	if _spawn_timer < spawn_interval:
		return
	_spawn_timer -= spawn_interval

	if enemies.size() >= MAX_ACTIVE_ENEMIES:
		return

	var origin: Vector2 = _pick_offscreen_spawn_pos(player.global_position, visible_half_extents, arena_half_size)
	var tank_count: int = _count_type("tank")

	# Working Tank guarantee timer (fixed from v3)
	if tank_count < _tank_max_active and _time_since_last_tank >= _tank_guarantee_interval:
		_time_since_last_tank = 0.0
		_spawn_single("tank", origin)
		return

	var creep_chance: float = 0.15 + (elapsed_time / 300.0)
	var tank_chance: float = 0.10 + (elapsed_time / 400.0)
	var scope_chance: float = 0.07 + (elapsed_time / 500.0)
	var overflow_chance: float = 0.04 + (elapsed_time / 800.0)

	var roll: float = randf()
	var spawn_type: String = "standard"
	var spawn_count: int = 1
	var p_level: int = player.level

	if roll < scope_chance and elapsed_time > 20.0:
		spawn_type = "scope_creep_large"
	elif roll < scope_chance + tank_chance and elapsed_time > 30.0 and tank_count < _tank_max_active:
		spawn_type = "tank"
		_time_since_last_tank = 0.0
	elif roll < scope_chance + tank_chance + creep_chance:
		spawn_type = "creep"
		spawn_count = randi_range(2, 4) + (p_level / 7)
	elif roll < scope_chance + tank_chance + creep_chance + overflow_chance and elapsed_time > 45.0:
		spawn_type = "buffer_overflow"
	else:
		spawn_type = "standard"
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


func _spawn_single(type_id: String, pos: Vector2) -> Enemy:
	var stats: Dictionary = _enemy_table.get(type_id, _enemy_table.get("standard", {})) as Dictionary
	var enemy := Enemy.new()
	add_child(enemy)
	enemy.setup(type_id, stats, pos)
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
