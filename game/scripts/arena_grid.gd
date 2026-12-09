class_name ArenaGrid
extends Node2D
## Seamless 32x32 pixel-art biome floor renderer supporting Blueprint, Code Matrix, and PCB Circuit.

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
]

@export var arena_half_size: Vector2 = Vector2(1536.0, 1536.0)

var current_biome_index: int = 0
var _tile_tex: Texture2D = null
var _border_color: Color = Color("#4caf50")


func _ready() -> void:
	select_biome(0)


func randomize_biome() -> void:
	select_biome(randi() % BIOMES.size())


func select_biome(index: int) -> void:
	current_biome_index = posmod(index, BIOMES.size())
	var biome: Dictionary = BIOMES[current_biome_index]
	_tile_tex = SpriteCache.get_tex(str(biome["tile"]))
	_border_color = Color(str(biome["border"]))
	queue_redraw()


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

	# Glowing neon arena border
	draw_rect(rect.grow(3.0), Color(_border_color.r, _border_color.g, _border_color.b, 0.25), false, 6.0)
	draw_rect(rect, _border_color, false, 2.5)
