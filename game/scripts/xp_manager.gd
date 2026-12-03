class_name XpManager
extends Node2D
## Batched XP gem manager with magnetic pickup acceleration toward the player.

signal xp_collected(amount: float)

const BASE_PICKUP_RADIUS: float = 48.0
const COLLECT_DISTANCE: float = 14.0
const MAGNET_SPEED: float = 340.0
const MAX_ORBS: int = 400

var _orbs: Array[Dictionary] = []


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE


func spawn_orb(pos: Vector2, xp_value: float) -> void:
	if _orbs.size() >= MAX_ORBS:
		# Merge into oldest orb to keep total XP fair without unbounded node count
		_orbs[0]["value"] = float(_orbs[0]["value"]) + xp_value
		return
	var jitter := Vector2(randf_range(-6.0, 6.0), randf_range(-6.0, 6.0))
	_orbs.append({
		"pos": pos + jitter,
		"value": xp_value,
		"magnetized": false,
		"speed": 90.0,
	})
	queue_redraw()


func update_orbs(delta: float, player_pos: Vector2, pickup_radius_mult: float) -> void:
	if _orbs.is_empty():
		return

	var pickup_radius: float = BASE_PICKUP_RADIUS * pickup_radius_mult
	var pickup_sq: float = pickup_radius * pickup_radius
	var collect_sq: float = COLLECT_DISTANCE * COLLECT_DISTANCE
	var collected_total: float = 0.0

	var i: int = _orbs.size() - 1
	while i >= 0:
		var orb: Dictionary = _orbs[i]
		var pos: Vector2 = orb["pos"] as Vector2
		var to_player: Vector2 = player_pos - pos
		var dist_sq: float = to_player.length_squared()

		if dist_sq <= collect_sq:
			collected_total += float(orb["value"])
			_orbs.remove_at(i)
		else:
			if dist_sq <= pickup_sq:
				orb["magnetized"] = true
			if bool(orb["magnetized"]):
				var spd: float = minf(MAGNET_SPEED, float(orb["speed"]) + 520.0 * delta)
				orb["speed"] = spd
				orb["pos"] = pos + to_player.normalized() * spd * delta
		i -= 1

	if collected_total > 0.0:
		xp_collected.emit(collected_total)

	queue_redraw()


func clear_all() -> void:
	_orbs.clear()
	queue_redraw()


func get_orb_count() -> int:
	return _orbs.size()


func _draw() -> void:
	for orb in _orbs:
		var pos: Vector2 = orb["pos"] as Vector2
		var val: float = float(orb["value"])
		var r: float = 5.0 if val >= 40.0 else 3.5
		var col: Color = Color("#39ff14") if val >= 40.0 else Color("#76c7c0")
		var pts := PackedVector2Array([
			pos + Vector2(0.0, -r),
			pos + Vector2(r, 0.0),
			pos + Vector2(0.0, r),
			pos + Vector2(-r, 0.0),
		])
		draw_colored_polygon(pts, col)
		draw_polyline(PackedVector2Array([pts[0], pts[1], pts[2], pts[3], pts[0]]), Color("#0b0e14"), 1.0)
