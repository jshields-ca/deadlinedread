class_name XpManager
extends Node2D
## Batched pixel-art XP gem manager with magnetic pickup acceleration toward the player.

signal xp_collected(amount: float)

const BASE_PICKUP_RADIUS: float = 48.0
const COLLECT_DISTANCE: float = 14.0
const MAGNET_SPEED: float = 340.0
const MAX_ORBS: int = 400

var _orbs: Array[Dictionary] = []
var _tex_small: Texture2D = null
var _tex_large: Texture2D = null
var _anim_time: float = 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	var mat := CanvasItemMaterial.new()
	mat.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	material = mat
	_tex_small = SpriteCache.get_tex("res://assets/sprites/xp_gem_small.png")
	_tex_large = SpriteCache.get_tex("res://assets/sprites/xp_gem_large.png")


func spawn_orb(pos: Vector2, xp_value: float) -> void:
	if _orbs.size() >= MAX_ORBS:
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
	_anim_time += delta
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


func magnetize_all() -> void:
	## Pulls every active XP gem across the arena toward the player (git pull Magnet powerup).
	for orb in _orbs:
		orb["magnetized"] = true
		orb["speed"] = maxf(float(orb["speed"]), 240.0)
	queue_redraw()


func get_orb_count() -> int:
	return _orbs.size()


func _draw() -> void:
	var shadow_tex: Texture2D = SpriteCache.get_shadow_tex()
	for orb in _orbs:
		var pos: Vector2 = orb["pos"] as Vector2
		var val: float = float(orb["value"])
		var is_large: bool = val >= 15.0
		var phase: float = (pos.x + pos.y) * 0.05
		var bob_y: float = sin(_anim_time * 4.5 + phase) * 1.4
		if shadow_tex != null:
			var sw: float = 12.0 if is_large else 9.0
			draw_texture_rect(
				shadow_tex,
				Rect2(pos + Vector2(-sw * 0.5, 4.0), Vector2(sw, sw * 0.45)),
				false,
				Color(1.0, 1.0, 1.0, 0.65)
			)
		var tex: Texture2D = _tex_large if is_large else _tex_small
		var draw_pos: Vector2 = pos + Vector2(0.0, bob_y)
		if tex != null:
			var sz: float = 14.0 if is_large else 11.0
			draw_texture_rect(tex, Rect2(draw_pos - Vector2(sz, sz) * 0.5, Vector2(sz, sz)), false)
			if is_large and sin(_anim_time * 6.0 + phase) > 0.72:
				draw_rect(Rect2(draw_pos + Vector2(-3.0, -4.0), Vector2(2.0, 2.0)), Color.WHITE, true)
		else:
			var r: float = 5.0 if is_large else 3.5
			var col: Color = Color("#39ff14") if is_large else Color("#76c7c0")
			draw_circle(draw_pos, r, col)
