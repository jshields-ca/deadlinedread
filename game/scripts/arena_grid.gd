class_name ArenaGrid
extends Node2D
## Procedural Blueprint arena floor placeholder until Phase 2 32x32 pixel tilesets land.

@export var arena_half_size: Vector2 = Vector2(960.0, 960.0)
@export var grid_step: float = 32.0


func _draw() -> void:
	var rect := Rect2(-arena_half_size, arena_half_size * 2.0)
	draw_rect(rect, Color("#181c20"), true)

	var line_color := Color(0.39, 0.71, 1.0, 0.09)
	var major_color := Color(0.39, 0.71, 1.0, 0.18)

	var x: float = -arena_half_size.x
	var col_idx: int = 0
	while x <= arena_half_size.x:
		var c: Color = major_color if (col_idx % 4 == 0) else line_color
		draw_line(Vector2(x, -arena_half_size.y), Vector2(x, arena_half_size.y), c, 1.0)
		x += grid_step
		col_idx += 1

	var y: float = -arena_half_size.y
	var row_idx: int = 0
	while y <= arena_half_size.y:
		var c: Color = major_color if (row_idx % 4 == 0) else line_color
		draw_line(Vector2(-arena_half_size.x, y), Vector2(arena_half_size.x, y), c, 1.0)
		y += grid_step
		row_idx += 1

	draw_rect(rect, Color("#4caf50"), false, 3.0)
