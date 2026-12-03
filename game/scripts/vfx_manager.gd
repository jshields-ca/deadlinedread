class_name VfxManager
extends Node2D
## Batched particle and shockwave renderer for hit sparks, deaths, and Tank explosions.

const MAX_PARTICLES: int = 350

var _particles: Array[Dictionary] = []
var _shockwaves: Array[Dictionary] = []


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE


func _process(delta: float) -> void:
	if _particles.is_empty() and _shockwaves.is_empty():
		return

	var i: int = _particles.size() - 1
	while i >= 0:
		var p: Dictionary = _particles[i]
		p["age"] = float(p["age"]) + delta
		if float(p["age"]) >= float(p["lifetime"]):
			_particles.remove_at(i)
		else:
			p["pos"] = (p["pos"] as Vector2) + (p["vel"] as Vector2) * delta
			p["vel"] = (p["vel"] as Vector2) * maxf(0.0, 1.0 - delta * 4.5)
		i -= 1

	var j: int = _shockwaves.size() - 1
	while j >= 0:
		var s: Dictionary = _shockwaves[j]
		s["age"] = float(s["age"]) + delta
		if float(s["age"]) >= float(s["duration"]):
			_shockwaves.remove_at(j)
		j -= 1

	queue_redraw()


func add_hit_sparks(pos: Vector2, color: Color) -> void:
	_spawn_burst(pos, color, 4, Vector2(45.0, 95.0), Vector2(2.0, 3.0), Vector2(0.14, 0.22))


func add_death_burst(pos: Vector2, color: Color) -> void:
	_spawn_burst(pos, color, 9, Vector2(65.0, 145.0), Vector2(2.5, 4.5), Vector2(0.22, 0.38))


func add_tank_shockwave(pos: Vector2, color: Color) -> void:
	_spawn_burst(pos, color, 14, Vector2(80.0, 180.0), Vector2(3.0, 5.5), Vector2(0.30, 0.52))
	_spawn_burst(pos, Color.WHITE, 6, Vector2(70.0, 150.0), Vector2(2.5, 4.5), Vector2(0.25, 0.40))
	_shockwaves.append({
		"pos": pos,
		"color": color,
		"max_radius": randf_range(76.0, 108.0),
		"duration": 0.42,
		"age": 0.0,
	})
	queue_redraw()


func clear_all() -> void:
	_particles.clear()
	_shockwaves.clear()
	queue_redraw()


func _spawn_burst(
	pos: Vector2,
	color: Color,
	count: int,
	speed_range: Vector2,
	size_range: Vector2,
	life_range: Vector2
) -> void:
	for _k in range(count):
		if _particles.size() >= MAX_PARTICLES:
			_particles.remove_at(0)
		var angle: float = randf() * TAU
		var speed: float = randf_range(speed_range.x, speed_range.y)
		_particles.append({
			"pos": pos,
			"vel": Vector2.from_angle(angle) * speed,
			"color": color,
			"size": randf_range(size_range.x, size_range.y),
			"lifetime": randf_range(life_range.x, life_range.y),
			"age": 0.0,
		})
	queue_redraw()


func _draw() -> void:
	for s in _shockwaves:
		var progress: float = clampf(float(s["age"]) / float(s["duration"]), 0.0, 1.0)
		var radius: float = float(s["max_radius"]) * progress
		var col: Color = s["color"] as Color
		col.a = 0.55 * (1.0 - progress)
		var width: float = 5.0 * (1.0 - progress) + 1.5
		draw_arc(s["pos"] as Vector2, radius, 0.0, TAU, 32, col, width)

	for p in _particles:
		var ratio: float = 1.0 - clampf(float(p["age"]) / float(p["lifetime"]), 0.0, 1.0)
		var col: Color = p["color"] as Color
		col.a = ratio
		var sz: float = float(p["size"]) * (0.5 + 0.5 * ratio)
		var pos: Vector2 = p["pos"] as Vector2
		draw_rect(Rect2(pos - Vector2(sz, sz) * 0.5, Vector2(sz, sz)), col, true)
