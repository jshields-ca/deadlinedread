class_name PickupManager
extends Node2D
## Manages rare arena powerups (Espresso Shot, git pull Magnet, rm -rf Purge) with bobbing neon glow.

signal pickup_collected(pickup_type: String, pos: Vector2)

const PICKUP_COLLECT_RADIUS: float = 24.0
const MAX_ACTIVE_PICKUPS: int = 6
const PERIODIC_SPAWN_INTERVAL: float = 42.0
const PICKUP_LIFETIME: float = 55.0

const PICKUP_COLORS: Dictionary = {
	"espresso": Color("#f59e0b"),
	"magnet": Color("#00e5ff"),
	"purge": Color("#ff3b3b"),
}

const PICKUP_LABELS: Dictionary = {
	"espresso": "ESPRESSO",
	"magnet": "GIT PULL",
	"purge": "RM -RF",
}

var _pickups: Array[Dictionary] = []
var _periodic_timer: float = 0.0
var _anim_time: float = 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE


func reset() -> void:
	_pickups.clear()
	_periodic_timer = 15.0
	_anim_time = 0.0
	queue_redraw()


func spawn_pickup(pos: Vector2, pickup_type: String) -> void:
	if _pickups.size() >= MAX_ACTIVE_PICKUPS:
		_pickups.remove_at(0)
	_pickups.append({
		"pos": pos,
		"type": pickup_type,
		"age": 0.0,
		"phase": randf() * TAU,
	})
	queue_redraw()


func spawn_random_pickup(pos: Vector2) -> void:
	var roll: float = randf()
	if roll < 0.44:
		spawn_pickup(pos, "espresso")
	elif roll < 0.80:
		spawn_pickup(pos, "magnet")
	else:
		spawn_pickup(pos, "purge")


func step_pickups(delta: float, player_pos: Vector2, arena_half_size: Vector2) -> void:
	_anim_time += delta
	_periodic_timer += delta
	if _periodic_timer >= PERIODIC_SPAWN_INTERVAL and _pickups.size() < MAX_ACTIVE_PICKUPS:
		_periodic_timer = 0.0
		var angle: float = randf() * TAU
		var dist: float = randf_range(210.0, 380.0)
		var margin: float = 90.0
		var raw: Vector2 = player_pos + Vector2.from_angle(angle) * dist
		var clamped := Vector2(
			clampf(raw.x, -arena_half_size.x + margin, arena_half_size.x - margin),
			clampf(raw.y, -arena_half_size.y + margin, arena_half_size.y - margin)
		)
		spawn_random_pickup(clamped)

	if _pickups.is_empty():
		return

	var collect_sq: float = PICKUP_COLLECT_RADIUS * PICKUP_COLLECT_RADIUS
	var i: int = _pickups.size() - 1
	while i >= 0:
		var item: Dictionary = _pickups[i]
		var pos: Vector2 = item["pos"] as Vector2
		item["age"] = float(item["age"]) + delta

		if player_pos.distance_squared_to(pos) <= collect_sq:
			var p_type: String = str(item["type"])
			_pickups.remove_at(i)
			pickup_collected.emit(p_type, pos)
		elif float(item["age"]) >= PICKUP_LIFETIME:
			_pickups.remove_at(i)
		i -= 1

	queue_redraw()


func get_glow_points() -> Array[Dictionary]:
	var pts: Array[Dictionary] = []
	for item in _pickups:
		var p_type: String = str(item["type"])
		var col: Color = PICKUP_COLORS.get(p_type, Color("#00e5ff")) as Color
		pts.append({"pos": item["pos"] as Vector2, "radius": 34.0, "color": col, "alpha": 0.34})
	return pts


func _draw() -> void:
	var shadow_tex: Texture2D = SpriteCache.get_shadow_tex()
	for item in _pickups:
		var age: float = float(item["age"])
		if age > PICKUP_LIFETIME - 6.0 and int(age * 10.0) % 2 == 0:
			continue

		var pos: Vector2 = item["pos"] as Vector2
		var p_type: String = str(item["type"])
		var phase: float = float(item["phase"])
		var bob_y: float = sin(_anim_time * 4.5 + phase) * 3.0
		var draw_pos: Vector2 = pos + Vector2(0.0, bob_y)
		var glow_col: Color = PICKUP_COLORS.get(p_type, Color("#00e5ff")) as Color
		var pulse_r: float = 14.0 + sin(_anim_time * 6.0 + phase) * 2.0

		if shadow_tex != null:
			var s_scale: float = 1.0 - bob_y * 0.045
			var sw: float = 24.0 * s_scale
			draw_texture_rect(
				shadow_tex,
				Rect2(pos + Vector2(-sw * 0.5, 8.0), Vector2(sw, sw * 0.42)),
				false,
				Color(1.0, 1.0, 1.0, 0.85)
			)
		else:
			draw_circle(pos + Vector2(0.0, 9.0), 8.5, Color(0.0, 0.0, 0.0, 0.32))
		draw_circle(draw_pos, pulse_r, Color(glow_col.r, glow_col.g, glow_col.b, 0.16))
		draw_arc(draw_pos, pulse_r, 0.0, TAU, 24, Color(glow_col.r, glow_col.g, glow_col.b, 0.65), 1.5)

		var tex: Texture2D = SpriteCache.get_pickup_tex(p_type)
		if tex != null:
			draw_texture_rect(tex, Rect2(draw_pos - Vector2(12.0, 12.0), Vector2(24.0, 24.0)), false)
		else:
			draw_circle(draw_pos, 9.0, glow_col)
