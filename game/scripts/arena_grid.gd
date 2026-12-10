class_name ArenaGrid
extends Node2D
## Seamless pixel-art biome floor renderer with normal-mapped tiles, decals, and twinkling stars.

const BIOMES: Array[Dictionary] = [
	{
		"id": "blueprint",
		"name": "Blueprint",
		"tile": "res://assets/tilesets/tile_blueprint.png",
		"border": "#38bdf8",
	},
	{
		"id": "code",
		"name": "Code Matrix",
		"tile": "res://assets/tilesets/tile_code.png",
		"border": "#4caf50",
	},
	{
		"id": "circuit",
		"name": "PCB Circuit",
		"tile": "res://assets/tilesets/tile_circuit.png",
		"border": "#39ff14",
	},
	{
		"id": "geocities",
		"name": "GeoCities Starfield",
		"tile": "res://assets/tilesets/tile_geocities.png",
		"border": "#ff4fd8",
		"decals": "res://assets/tilesets/decals_geocities.png",
		"landmarks": "res://assets/tilesets/landmarks_geocities.png",
		"twinkle": "res://assets/tilesets/fx_twinkle_sheet.png",
	},
]

const DECAL_COUNT: int = 280
const LANDMARK_COUNT: int = 64
const TWINKLE_COUNT: int = 420
const PARALLAX_STAR_COUNT: int = 180

@export var arena_half_size: Vector2 = Vector2(1536.0, 1536.0)

var current_biome_index: int = 0
var _tile_tex: Texture2D = null
var _decal_tex: Texture2D = null
var _landmark_tex: Texture2D = null
var _twinkle_tex: Texture2D = null
var _border_color: Color = Color("#4caf50")
var _decals: Array[Dictionary] = []
var _landmarks: Array[Dictionary] = []
var _twinkles: Array[Dictionary] = []
var _parallax_stars: Array[Dictionary] = []
var _twinkle_time: float = 0.0
var _redraw_accum: float = 0.0
var _overlay_node: Node2D = null


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
	_overlay_node = Node2D.new()
	_overlay_node.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_overlay_node.material = SpriteCache.get_pixel_material(false)
	_overlay_node.draw.connect(_draw_overlay)
	add_child(_overlay_node)
	select_biome(0)


func _process(delta: float) -> void:
	if _twinkle_tex == null and _parallax_stars.is_empty():
		return
	_twinkle_time += delta
	_redraw_accum += delta
	if _redraw_accum >= 0.08:
		_redraw_accum -= 0.08
		if _overlay_node != null:
			_overlay_node.queue_redraw()


func randomize_biome() -> void:
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--biome="):
			var requested: String = arg.substr(8).strip_edges().to_lower()
			if select_biome_by_id(requested):
				return
	select_biome(randi() % BIOMES.size())


func select_biome_by_id(biome_id: String) -> bool:
	for i in range(BIOMES.size()):
		if str(BIOMES[i]["id"]) == biome_id:
			select_biome(i)
			return true
	return false


func select_biome(index: int) -> void:
	current_biome_index = posmod(index, BIOMES.size())
	var biome: Dictionary = BIOMES[current_biome_index]
	var tile_path: String = str(biome["tile"])
	_tile_tex = SpriteCache.get_lit_tex(tile_path)
	material = SpriteCache.get_pixel_material(SpriteCache.has_normal(tile_path))
	_border_color = Color(str(biome["border"]))

	var decal_path: String = str(biome.get("decals", ""))
	_decal_tex = SpriteCache.get_tex(decal_path) if not decal_path.is_empty() else null
	var lm_path: String = str(biome.get("landmarks", ""))
	_landmark_tex = SpriteCache.get_tex(lm_path) if not lm_path.is_empty() else null
	var twinkle_path: String = str(biome.get("twinkle", ""))
	_twinkle_tex = SpriteCache.get_tex(twinkle_path) if not twinkle_path.is_empty() else null

	_decals.clear()
	_landmarks.clear()
	_twinkles.clear()
	_parallax_stars.clear()
	_twinkle_time = 0.0
	_redraw_accum = 0.0

	var rng := RandomNumberGenerator.new()
	rng.randomize()
	var pad: float = 48.0
	var max_x: float = maxf(64.0, arena_half_size.x - pad)
	var max_y: float = maxf(64.0, arena_half_size.y - pad)
	if _landmark_tex != null:
		# Guaranteed landmarks near origin so GeoCities identity reads immediately on frame 1
		_landmarks.append({"pos": Vector2(-128.0, -110.0), "idx": 1})
		_landmarks.append({"pos": Vector2(128.0, 118.0), "idx": 0})
		_landmarks.append({"pos": Vector2(148.0, -118.0), "idx": 2})
		for _i in range(LANDMARK_COUNT):
			var lx: float = roundf(rng.randf_range(-max_x + 48.0, max_x - 48.0) / 128.0) * 128.0
			var ly: float = roundf(rng.randf_range(-max_y + 32.0, max_y - 32.0) / 128.0) * 128.0
			if Vector2(lx, ly).length() < 190.0:
				continue
			_landmarks.append({"pos": Vector2(lx, ly), "idx": rng.randi() % 4})
	if _decal_tex != null:
		for _i in range(DECAL_COUNT):
			_decals.append({
				"pos": Vector2(rng.randf_range(-max_x, max_x), rng.randf_range(-max_y, max_y)),
				"idx": rng.randi() % 8,
			})
	if _twinkle_tex != null:
		for _i in range(TWINKLE_COUNT):
			_twinkles.append({
				"pos": Vector2(rng.randf_range(-max_x, max_x), rng.randf_range(-max_y, max_y)),
				"phase": rng.randf_range(0.0, 12.0),
			})
		var star_cols: Array[Color] = [
			Color(0.45, 0.72, 1.0, 0.35),
			Color(0.88, 0.48, 0.96, 0.32),
			Color(0.32, 0.92, 0.95, 0.32),
			Color(0.95, 0.88, 0.55, 0.28),
		]
		for i in range(PARALLAX_STAR_COUNT):
			_parallax_stars.append({
				"pos": Vector2(rng.randf_range(-max_x, max_x), rng.randf_range(-max_y, max_y)),
				"size": 2.0 if (i % 5 == 0) else 1.5,
				"col": star_cols[i % star_cols.size()],
			})
	queue_redraw()
	if _overlay_node != null:
		_overlay_node.queue_redraw()


func get_biome_id() -> String:
	return str(BIOMES[current_biome_index]["id"])


func get_biome_name() -> String:
	return str(BIOMES[current_biome_index]["name"])


func _draw() -> void:
	var rect := Rect2(-arena_half_size, arena_half_size * 2.0)
	if _tile_tex != null:
		draw_texture_rect(_tile_tex, rect, true)
	else:
		draw_rect(rect, Color("#181c20"), true)


func _draw_overlay() -> void:
	if _overlay_node == null:
		return
	var rect := Rect2(-arena_half_size, arena_half_size * 2.0)

	# 2-layer parallax deep starfield drifting behind floor landmarks
	if not _parallax_stars.is_empty():
		var cam: Camera2D = get_viewport().get_camera_2d()
		var cam_pos: Vector2 = cam.get_screen_center_position() if cam != null else Vector2.ZERO
		var parallax_off: Vector2 = cam_pos * 0.16
		var span_x: float = arena_half_size.x * 2.0
		var span_y: float = arena_half_size.y * 2.0
		for star in _parallax_stars:
			var base_p: Vector2 = (star["pos"] as Vector2) + parallax_off
			var px: float = wrapf(base_p.x, -arena_half_size.x, arena_half_size.x)
			var py: float = wrapf(base_p.y, -arena_half_size.y, arena_half_size.y)
			if absf(px) > span_x * 0.5 or absf(py) > span_y * 0.5:
				continue
			var sz: float = float(star["size"])
			var scol: Color = star["col"] as Color
			_overlay_node.draw_rect(Rect2(px, py, sz, sz), scol, true)

	# Oversized recessed 128x64 GeoCities homepage landmarks
	if _landmark_tex != null:
		var ltint := Color(1.0, 1.0, 1.0, 0.72)
		var blink_on: bool = int(_twinkle_time * 3.0) % 2 == 0
		for lm in _landmarks:
			var lpos: Vector2 = lm["pos"] as Vector2
			var lidx: int = int(lm["idx"])
			var src := Rect2(float(lidx * 128), 0.0, 128.0, 64.0)
			_overlay_node.draw_texture_rect_region(
				_landmark_tex,
				Rect2(lpos - Vector2(64.0, 32.0), Vector2(128.0, 64.0)),
				src,
				ltint
			)
			if lidx == 0 and blink_on:
				var amb := Color(1.0, 0.85, 0.2, 0.75)
				_overlay_node.draw_rect(Rect2(lpos + Vector2(-41.0, -7.0), Vector2(3.0, 3.0)), amb, true)
				_overlay_node.draw_rect(Rect2(lpos + Vector2(39.0, -7.0), Vector2(3.0, 3.0)), amb, true)

	if _decal_tex != null:
		var dtint := Color(1.0, 1.0, 1.0, 0.78)
		for decal in _decals:
			var dpos: Vector2 = decal["pos"] as Vector2
			var didx: int = int(decal["idx"])
			var src := Rect2(float(didx * 32), 0.0, 32.0, 32.0)
			_overlay_node.draw_texture_rect_region(
				_decal_tex,
				Rect2(dpos - Vector2(16.0, 16.0), Vector2(32.0, 32.0)),
				src,
				dtint
			)

	if _twinkle_tex != null:
		for tw in _twinkles:
			var tpos: Vector2 = tw["pos"] as Vector2
			var f_idx: int = int(_twinkle_time * 4.5 + float(tw["phase"])) % 4
			var src := Rect2(float(f_idx * 8), 0.0, 8.0, 8.0)
			_overlay_node.draw_texture_rect_region(
				_twinkle_tex,
				Rect2(tpos - Vector2(4.0, 4.0), Vector2(8.0, 8.0)),
				src
			)

	# Glowing neon arena border
	_overlay_node.draw_rect(
		rect.grow(3.0),
		Color(_border_color.r, _border_color.g, _border_color.b, 0.25),
		false,
		6.0
	)
	_overlay_node.draw_rect(rect, _border_color, false, 2.5)
