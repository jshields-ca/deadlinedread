class_name VfxManager
extends Node2D
## Batched renderer for hit sparks, death bursts, Tank shockwaves, and floating damage numbers.

const MAX_PARTICLES: int = 350
const MAX_DAMAGE_NUMBERS: int = 80

var show_damage_numbers: bool = true

var _particles: Array[Dictionary] = []
var _shockwaves: Array[Dictionary] = []
var _damage_numbers: Array[Dictionary] = []
var _dmg_font: Font = null


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	var mat := CanvasItemMaterial.new()
	mat.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	material = mat
	if ResourceLoader.exists("res://assets/fonts/font_hud_bold.tres"):
		_dmg_font = load("res://assets/fonts/font_hud_bold.tres") as Font


func _process(delta: float) -> void:
	if _particles.is_empty() and _shockwaves.is_empty() and _damage_numbers.is_empty():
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

	var k: int = _damage_numbers.size() - 1
	while k >= 0:
		var dn: Dictionary = _damage_numbers[k]
		dn["age"] = float(dn["age"]) + delta
		if float(dn["age"]) >= float(dn["lifetime"]):
			_damage_numbers.remove_at(k)
		else:
			dn["pos"] = (dn["pos"] as Vector2) + (dn["vel"] as Vector2) * delta
			dn["vel"] = (dn["vel"] as Vector2) * maxf(0.0, 1.0 - delta * 2.5)
		k -= 1

	queue_redraw()


func add_hit_sparks(pos: Vector2, color: Color) -> void:
	_spawn_burst(pos, color, 4, Vector2(45.0, 95.0), Vector2(2.0, 3.0), Vector2(0.14, 0.22))


func add_ember_spark(pos: Vector2, color: Color) -> void:
	if _particles.size() >= MAX_PARTICLES:
		_particles.remove_at(0)
	_particles.append({
		"pos": pos + Vector2(randf_range(-9.0, 9.0), randf_range(-5.0, 5.0)),
		"vel": Vector2(randf_range(-16.0, 16.0), randf_range(-42.0, -22.0)),
		"color": color,
		"size": randf_range(2.0, 3.4),
		"lifetime": randf_range(0.32, 0.56),
		"age": 0.0,
	})
	queue_redraw()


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


func add_evolution_burst(pos: Vector2) -> void:
	_spawn_burst(pos, Color("#ffe600"), 22, Vector2(110.0, 260.0), Vector2(3.5, 6.5), Vector2(0.45, 0.80))
	_spawn_burst(pos, Color("#48f5ff"), 14, Vector2(90.0, 220.0), Vector2(3.0, 5.5), Vector2(0.40, 0.72))
	_spawn_burst(pos, Color.WHITE, 10, Vector2(70.0, 170.0), Vector2(3.0, 5.0), Vector2(0.30, 0.55))
	_shockwaves.append({"pos": pos, "color": Color("#ffe600"), "max_radius": 215.0, "duration": 0.62, "age": 0.0})
	_shockwaves.append({"pos": pos, "color": Color("#48f5ff"), "max_radius": 152.0, "duration": 0.48, "age": 0.0})
	_shockwaves.append({"pos": pos, "color": Color.WHITE, "max_radius": 96.0, "duration": 0.34, "age": 0.0})
	queue_redraw()


func add_evo_impact(pos: Vector2, color: Color) -> void:
	_spawn_burst(pos, Color.WHITE, 3, Vector2(75.0, 155.0), Vector2(2.5, 4.0), Vector2(0.14, 0.24))
	_spawn_burst(pos, color, 2, Vector2(75.0, 145.0), Vector2(2.5, 4.2), Vector2(0.14, 0.24))
	if _shockwaves.size() < 40:
		_shockwaves.append({"pos": pos, "color": color, "max_radius": 26.0, "duration": 0.16, "age": 0.0})
	queue_redraw()


func add_damage_number(pos: Vector2, amount: float, color: Color = Color.WHITE) -> void:
	if not show_damage_numbers:
		return
	if _damage_numbers.size() >= MAX_DAMAGE_NUMBERS:
		_damage_numbers.remove_at(0)
	var jitter := Vector2(randf_range(-8.0, 8.0), -10.0 + randf_range(-4.0, 2.0))
	var is_big: bool = amount >= 25.0
	_damage_numbers.append({
		"pos": pos + jitter,
		"vel": Vector2(randf_range(-10.0, 10.0), -34.0),
		"text": str(int(round(amount))),
		"color": Color("#ffe600") if is_big else color,
		"size": 12 if is_big else 10,
		"lifetime": 0.48,
		"age": 0.0,
	})
	queue_redraw()


func add_callout(pos: Vector2, text: String, color: Color = Color("#00e5ff")) -> void:
	if _damage_numbers.size() >= MAX_DAMAGE_NUMBERS:
		_damage_numbers.remove_at(0)
	_damage_numbers.append({
		"pos": pos + Vector2(0.0, -18.0),
		"vel": Vector2(0.0, -26.0),
		"text": text,
		"color": color,
		"size": 12,
		"lifetime": 1.15,
		"age": 0.0,
	})
	queue_redraw()


func clear_all() -> void:
	_particles.clear()
	_shockwaves.clear()
	_damage_numbers.clear()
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

	var font: Font = _dmg_font if _dmg_font != null else ThemeDB.fallback_font
	for dn in _damage_numbers:
		var alpha: float = 1.0 - clampf(float(dn["age"]) / float(dn["lifetime"]), 0.0, 1.0)
		var pos: Vector2 = dn["pos"] as Vector2
		var txt: String = str(dn["text"])
		var fsize: int = int(dn["size"])
		var col: Color = dn["color"] as Color
		col.a = alpha
		var shadow := Color(0.04, 0.05, 0.08, alpha * 0.9)
		draw_string(font, pos + Vector2(1.0, 1.0), txt, HORIZONTAL_ALIGNMENT_CENTER, -1, fsize, shadow)
		draw_string(font, pos, txt, HORIZONTAL_ALIGNMENT_CENTER, -1, fsize, col)
