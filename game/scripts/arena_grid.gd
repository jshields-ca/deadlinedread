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
		"twinkle": "res://assets/tilesets/fx_twinkle_sheet.png",
	},
]

const DECAL_COUNT: int = 220
const TWINKLE_COUNT: int = 300

@export var arena_half_size: Vector2 = Vector2(1536.0, 1536.0)

var current_biome_index: int = 0
var _tile_tex: Texture2D = null
var _decal_tex: Texture2D = null
var _twinkle_tex: Texture2D = null
var _border_color: Color = Color("#4caf50")
var _decals: Array[Dictionary] = []
var _twinkles: Array[Dictionary] = []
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
	if _twinkle_tex == null or _twinkles.is_empty():
		return
	_twinkle_time += delta
	_redraw_accum += delta
	if _redraw_accum >= 0.1:
		_redraw_accum -= 0.1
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
	var twinkle_path: String = str(biome.get("twinkle", ""))
	_twinkle_tex = SpriteCache.get_tex(twinkle_path) if not twinkle_path.is_empty() else null

	_decals.clear()
	_twinkles.clear()
	_twinkle_time = 0.0
	_redraw_accum = 0.0

	var rng := RandomNumberGenerator.new()
	rng.randomize()
	var pad: float = 48.0
	var max_x: float = maxf(64.0, arena_half_size.x - pad)
	var max_y: float = maxf(64.0, arena_half_size.y - pad)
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
	if _decal_tex != null:
		var dtint := Color(1.0, 1.0, 1.0, 0.72)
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
