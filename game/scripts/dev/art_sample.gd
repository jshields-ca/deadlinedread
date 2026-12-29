class_name ArtSampleShowcase
extends Node2D
## Side-by-side dev showcase comparing v0.4.0 legacy sprites against v0.5.0 Hi-Bit sample slice.

const ORBIT_RADIUS: float = 140.0
const ORBIT_PERIOD: float = 4.0
const ORBIT_CENTER: Vector2 = Vector2(0.0, 10.0)
const SHEET_FRAME: float = 48.0

var _time: float = 0.0
var _before_node: Node2D = null
var _bubble_node: Node2D = null
var _after_lit_node: Node2D = null
var _after_wizard_node: Node2D = null
var _after_syntax_node: Node2D = null
var _after_popup_node: Node2D = null
var _after_quicksave_node: Node2D = null
var _after_emissive_node: Node2D = null
var _after_unlit_node: Node2D = null
var _label_node: Node2D = null
var _font: Font = null
var _shadow_tex: Texture2D = null

var _old_wizard: Texture2D = null
var _bubble_wizard: Texture2D = null
var _old_bug: Texture2D = null
var _old_creep: Texture2D = null
var _old_quicksave: Texture2D = null

var _v3_wizard: Texture2D = null
var _v3_emissive: Texture2D = null
var _new_syntax: Texture2D = null
var _new_syntax_e: Texture2D = null
var _new_popup: Texture2D = null
var _new_popup_e: Texture2D = null
var _new_quicksave: Texture2D = null
var _new_quicksave_e: Texture2D = null
var _geo_shrine: Texture2D = null

@onready var arena_grid: ArenaGrid = $ArenaGrid
@onready var orbit_light: PointLight2D = $OrbitLight


func _ready() -> void:
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	if arena_grid != null:
		arena_grid.select_biome_by_id("geocities")

	if ResourceLoader.exists("res://assets/fonts/font_hud_bold.tres"):
		_font = load("res://assets/fonts/font_hud_bold.tres") as Font
	else:
		_font = ThemeDB.fallback_font
	_shadow_tex = SpriteCache.get_shadow_tex()

	var wiz_path: String = "res://assets/sprites/player_sheet_v3.png"
	var syn_path: String = "res://assets/sprites/enemy_syntax_error_sheet.png"
	var pop_path: String = "res://assets/sprites/enemy_popup_ad_sheet.png"
	var qs_path: String = "res://assets/sprites/pickup_quick_save_sheet.png"
	_old_wizard = SpriteCache.get_tex("res://assets/sprites/player_sheet.png")
	_bubble_wizard = SpriteCache.get_lit_tex_custom(wiz_path, "res://assets/sprites/player_sheet_v3_bubble_n.png")
	_old_bug = SpriteCache.get_tex("res://assets/sprites/enemy_standard_sheet.png")
	_old_creep = SpriteCache.get_tex("res://assets/sprites/enemy_creep_sheet.png")
	_old_quicksave = SpriteCache.get_tex("res://assets/sprites/pickup_quick_save.png")

	_v3_wizard = SpriteCache.get_lit_tex(wiz_path)
	_v3_emissive = SpriteCache.get_emissive_tex(wiz_path)
	_new_syntax = SpriteCache.get_lit_tex(syn_path)
	_new_syntax_e = SpriteCache.get_emissive_tex(syn_path)
	_new_popup = SpriteCache.get_lit_tex(pop_path)
	_new_popup_e = SpriteCache.get_emissive_tex(pop_path)
	_new_quicksave = SpriteCache.get_lit_tex(qs_path)
	_new_quicksave_e = SpriteCache.get_emissive_tex(qs_path)
	_geo_shrine = SpriteCache.get_lit_tex("res://assets/props/prop_shrine_geocities.png")

	_before_node = Node2D.new()
	_before_node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	_before_node.draw.connect(_draw_before)
	add_child(_before_node)

	_bubble_node = Node2D.new()
	_bubble_node.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_bubble_node.material = SpriteCache.get_pixel_material(true, 0.65)
	_bubble_node.draw.connect(_draw_bubble)
	add_child(_bubble_node)

	_after_unlit_node = Node2D.new()
	_after_unlit_node.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_after_unlit_node.material = SpriteCache.get_pixel_material(false)
	_after_unlit_node.draw.connect(_draw_after_unlit)
	add_child(_after_unlit_node)

	_after_lit_node = Node2D.new()
	_after_lit_node.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_after_lit_node.material = SpriteCache.get_pixel_material(true, 0.65)
	_after_lit_node.draw.connect(_draw_after_lit)
	add_child(_after_lit_node)

	_after_wizard_node = Node2D.new()
	_after_wizard_node.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_after_wizard_node.material = SpriteCache.get_multilayer_material(wiz_path, 0.72, true)
	_after_wizard_node.draw.connect(_draw_after_wizard)
	add_child(_after_wizard_node)

	_after_syntax_node = Node2D.new()
	_after_syntax_node.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_after_syntax_node.material = SpriteCache.get_multilayer_material(syn_path, 0.72, true)
	_after_syntax_node.draw.connect(_draw_after_syntax)
	add_child(_after_syntax_node)

	_after_popup_node = Node2D.new()
	_after_popup_node.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_after_popup_node.material = SpriteCache.get_multilayer_material(pop_path, 0.72, true)
	_after_popup_node.draw.connect(_draw_after_popup)
	add_child(_after_popup_node)

	_after_quicksave_node = Node2D.new()
	_after_quicksave_node.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_after_quicksave_node.material = SpriteCache.get_multilayer_material(qs_path, 0.72, true)
	_after_quicksave_node.draw.connect(_draw_after_quicksave)
	add_child(_after_quicksave_node)

	_after_emissive_node = Node2D.new()
	_after_emissive_node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var em_unshaded := CanvasItemMaterial.new()
	em_unshaded.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	_after_emissive_node.material = em_unshaded
	_after_emissive_node.draw.connect(_draw_after_emissive)
	add_child(_after_emissive_node)

	_label_node = Node2D.new()
	var unshaded := CanvasItemMaterial.new()
	unshaded.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	_label_node.material = unshaded
	_label_node.draw.connect(_draw_labels)
	add_child(_label_node)


func _process(delta: float) -> void:
	_time += delta
	if orbit_light != null:
		var ang: float = _time * (TAU / ORBIT_PERIOD)
		orbit_light.position = ORBIT_CENTER + Vector2(cos(ang), sin(ang)) * ORBIT_RADIUS
	if _before_node != null:
		_before_node.queue_redraw()
	if _bubble_node != null:
		_bubble_node.queue_redraw()
	if _after_lit_node != null:
		_after_lit_node.queue_redraw()
	if _after_wizard_node != null:
		_after_wizard_node.queue_redraw()
	if _after_syntax_node != null:
		_after_syntax_node.queue_redraw()
	if _after_popup_node != null:
		_after_popup_node.queue_redraw()
	if _after_quicksave_node != null:
		_after_quicksave_node.queue_redraw()
	if _after_emissive_node != null:
		_after_emissive_node.queue_redraw()
	if _after_unlit_node != null:
		_after_unlit_node.queue_redraw()
	if _label_node != null:
		_label_node.queue_redraw()


func _draw_shadow(target: Node2D, pos: Vector2, width: float) -> void:
	if _shadow_tex != null:
		var h: float = width * 0.42
		target.draw_texture_rect(
			_shadow_tex,
			Rect2(pos.x - width * 0.5, pos.y - h * 0.5, width, h),
			false,
			Color(1.0, 1.0, 1.0, 0.8)
		)


func _draw_before() -> void:
	var row_y: float = -76.0
	if _old_wizard != null:
		var f_idx: int = int(_time * 8.0) % 4
		var src := Rect2(float(f_idx * 48), 0.0, 48.0, 48.0)
		_draw_shadow(_before_node, Vector2(-180.0, row_y + 18.0), 30.0)
		_before_node.draw_texture_rect_region(
			_old_wizard,
			Rect2(-200.0, row_y - 20.0, 40.0, 40.0),
			src
		)
	_draw_shadow(_before_node, Vector2(-95.0, row_y + 21.0), 32.0)
	if _old_bug != null:
		var f_idx: int = int(_time * 7.5) % 4
		var src := Rect2(float(f_idx * 32), 0.0, 32.0, 32.0)
		_draw_shadow(_before_node, Vector2(0.0, row_y + 15.0), 26.0)
		_before_node.draw_texture_rect_region(
			_old_bug,
			Rect2(-15.0, row_y - 15.0, 30.0, 30.0),
			src
		)
	if _old_creep != null:
		var f_idx: int = int(_time * 7.5) % 4
		var src := Rect2(float(f_idx * 32), 0.0, 32.0, 32.0)
		_draw_shadow(_before_node, Vector2(85.0, row_y + 13.0), 20.0)
		_before_node.draw_texture_rect_region(
			_old_creep,
			Rect2(73.75, row_y - 11.25, 22.5, 22.5),
			src
		)
	if _old_quicksave != null:
		_draw_shadow(_before_node, Vector2(170.0, row_y + 13.0), 22.0)
		_before_node.draw_texture_rect(
			_old_quicksave,
			Rect2(158.0, row_y - 12.0, 24.0, 24.0),
			false
		)


func _draw_bubble() -> void:
	if _bubble_wizard == null:
		return
	var row_y: float = -76.0
	var f_i: int = int(_time * 11.0) % 8
	var src := Rect2(float(f_i) * SHEET_FRAME, SHEET_FRAME, SHEET_FRAME, SHEET_FRAME)
	_bubble_node.draw_texture_rect_region(
		_bubble_wizard,
		Rect2(-119.0, row_y - 24.0, 48.0, 48.0),
		src
	)


func _wizard_states() -> Array[Dictionary]:
	return [
		{"x": -192.0, "row": 0, "count": 6, "fps": 6.0},
		{"x": -128.0, "row": 1, "count": 8, "fps": 11.0},
		{"x": -64.0, "row": 2, "count": 4, "fps": 9.0},
		{"x": 0.0, "row": 3, "count": 2, "fps": 7.0},
	]


func _draw_after_wizard() -> void:
	if _v3_wizard == null:
		return
	var row_y: float = 10.0
	for st in _wizard_states():
		var x_pos: float = float(st["x"])
		var row_i: int = int(st["row"])
		var f_i: int = int(_time * float(st["fps"])) % int(st["count"])
		var src := Rect2(float(f_i) * SHEET_FRAME, float(row_i) * SHEET_FRAME, SHEET_FRAME, SHEET_FRAME)
		_after_wizard_node.draw_texture_rect_region(
			_v3_wizard,
			Rect2(x_pos - 24.0, row_y - 24.0, 48.0, 48.0),
			src
		)


func _draw_after_emissive() -> void:
	var row_y: float = 10.0
	if _v3_emissive != null:
		for st in _wizard_states():
			var x_pos: float = float(st["x"])
			var row_i: int = int(st["row"])
			var f_i: int = int(_time * float(st["fps"])) % int(st["count"])
			var src := Rect2(float(f_i) * SHEET_FRAME, float(row_i) * SHEET_FRAME, SHEET_FRAME, SHEET_FRAME)
			_after_emissive_node.draw_texture_rect_region(
				_v3_emissive,
				Rect2(x_pos - 24.0, row_y - 24.0, 48.0, 48.0),
				src
			)
	if _new_syntax_e != null:
		var s_idx: int = int(_time * 9.0) % 8
		var src := Rect2(float(s_idx * 16), 0.0, 16.0, 16.0)
		_after_emissive_node.draw_texture_rect_region(_new_syntax_e, Rect2(52.0, row_y - 16.0, 32.0, 32.0), src)
		_after_emissive_node.draw_set_transform(Vector2(114.0, row_y), 0.0, Vector2(-1.0, 1.0))
		_after_emissive_node.draw_texture_rect_region(_new_syntax_e, Rect2(-16.0, -16.0, 32.0, 32.0), src)
		_after_emissive_node.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _new_popup_e != null:
		var p_idx: int = int(_time * 10.0) % 8
		var src := Rect2(float(p_idx * 24), 0.0, 24.0, 24.0)
		_after_emissive_node.draw_texture_rect_region(_new_popup_e, Rect2(152.0, row_y - 12.0, 24.0, 24.0), src)
		_after_emissive_node.draw_set_transform(Vector2(204.0, row_y), 0.0, Vector2(-1.0, 1.0))
		_after_emissive_node.draw_texture_rect_region(_new_popup_e, Rect2(-12.0, -12.0, 24.0, 24.0), src)
		_after_emissive_node.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _new_quicksave_e != null:
		var q_pos: Vector2 = _quicksave_draw_pos()
		var q_idx: int = int(_time * 10.0) % 8
		var q_src := Rect2(float(q_idx * 32), 0.0, 32.0, 32.0)
		_after_emissive_node.draw_texture_rect_region(
			_new_quicksave_e,
			Rect2(q_pos - Vector2(16.0, 16.0), Vector2(32.0, 32.0)),
			q_src
		)


func _quicksave_draw_pos() -> Vector2:
	var ppos := Vector2(0.0, 92.0)
	var bob_y: float = roundf(sin(_time * 4.5) * 3.0)
	var cycle_t: float = fmod(_time, 3.5)
	var drop_y: float = 0.0
	if cycle_t < 0.35:
		var t: float = cycle_t / 0.35
		if t < 0.65:
			var u: float = t / 0.65
			drop_y = lerpf(-24.0, 0.0, u * u)
		else:
			var u: float = (t - 0.65) / 0.35
			drop_y = -sin(u * PI) * 5.0
	return ppos + Vector2(0.0, bob_y + drop_y)


func _draw_after_quicksave() -> void:
	if _new_quicksave == null:
		return
	var q_pos: Vector2 = _quicksave_draw_pos()
	var q_idx: int = int(_time * 10.0) % 8
	var q_src := Rect2(float(q_idx * 32), 0.0, 32.0, 32.0)
	_after_quicksave_node.draw_texture_rect_region(
		_new_quicksave,
		Rect2(q_pos - Vector2(16.0, 16.0), Vector2(32.0, 32.0)),
		q_src
	)


func _draw_after_syntax() -> void:
	if _new_syntax == null:
		return
	var row_y: float = 10.0
	var s_idx: int = int(_time * 9.0) % 8
	var src := Rect2(float(s_idx * 16), 0.0, 16.0, 16.0)
	_after_syntax_node.draw_texture_rect_region(_new_syntax, Rect2(52.0, row_y - 16.0, 32.0, 32.0), src)
	_after_syntax_node.draw_set_transform(Vector2(114.0, row_y), 0.0, Vector2(-1.0, 1.0))
	_after_syntax_node.draw_texture_rect_region(_new_syntax, Rect2(-16.0, -16.0, 32.0, 32.0), src)
	_after_syntax_node.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _draw_after_popup() -> void:
	if _new_popup == null:
		return
	var row_y: float = 10.0
	var p_idx: int = int(_time * 10.0) % 8
	var src := Rect2(float(p_idx * 24), 0.0, 24.0, 24.0)
	_after_popup_node.draw_texture_rect_region(_new_popup, Rect2(152.0, row_y - 12.0, 24.0, 24.0), src)
	_after_popup_node.draw_set_transform(Vector2(204.0, row_y), 0.0, Vector2(-1.0, 1.0))
	_after_popup_node.draw_texture_rect_region(_new_popup, Rect2(-12.0, -12.0, 24.0, 24.0), src)
	_after_popup_node.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


func _draw_after_lit() -> void:
	if _geo_shrine != null:
		_after_lit_node.draw_texture_rect(
			_geo_shrine,
			Rect2(-164.0, 62.0, 48.0, 48.0),
			false
		)


func _draw_after_unlit() -> void:
	var row_y: float = 10.0
	for sx in [-192.0, -128.0, -64.0, 0.0]:
		_draw_shadow(_after_unlit_node, Vector2(sx, row_y + 23.0), 32.0)
	for sx in [68.0, 114.0]:
		_draw_shadow(_after_unlit_node, Vector2(sx, row_y + 15.0), 26.0)
	for sx in [164.0, 204.0]:
		_draw_shadow(_after_unlit_node, Vector2(sx, row_y + 13.0), 22.0)

	# Animated 32x32 Quick Save floppy backdrop (pillar, shadow, ring; lit sprite draws on _after_quicksave_node)
	_draw_shadow(_after_unlit_node, Vector2(-140.0, 108.0), 38.0)
	var ppos := Vector2(0.0, 92.0)
	var draw_pos: Vector2 = _quicksave_draw_pos()
	var glow_col := Color("#ef4444")
	var pillar_pts := PackedVector2Array([
		Vector2(ppos.x - 5.0, ppos.y + 6.0),
		Vector2(ppos.x + 5.0, ppos.y + 6.0),
		Vector2(ppos.x + 5.0, ppos.y - 40.0),
		Vector2(ppos.x - 5.0, ppos.y - 40.0),
	])
	var pillar_cols := PackedColorArray([
		Color(glow_col.r, glow_col.g, glow_col.b, 0.35),
		Color(glow_col.r, glow_col.g, glow_col.b, 0.35),
		Color(glow_col.r, glow_col.g, glow_col.b, 0.0),
		Color(glow_col.r, glow_col.g, glow_col.b, 0.0),
	])
	_after_unlit_node.draw_polygon(pillar_pts, pillar_cols)
	_draw_shadow(_after_unlit_node, ppos + Vector2(0.0, 10.0), 24.0)
	_after_unlit_node.draw_circle(draw_pos, 16.0, Color(glow_col.r, glow_col.g, glow_col.b, 0.14))
	_after_unlit_node.draw_arc(draw_pos, 16.0, 0.0, TAU, 24, Color(glow_col.r, glow_col.g, glow_col.b, 0.65), 1.5)


func _draw_label(text: String, pos: Vector2, width: float, size: int, col: Color) -> void:
	var sh := Color(0.03, 0.05, 0.1, 0.92)
	_label_node.draw_string(_font, pos + Vector2(1.0, 1.0), text, HORIZONTAL_ALIGNMENT_CENTER, width, size, sh)
	_label_node.draw_string(_font, pos, text, HORIZONTAL_ALIGNMENT_CENTER, width, size, col)


func _draw_labels() -> void:
	_draw_label("BEFORE (v0.4.0 Legacy & Old Bubble-Bevel Normal)", Vector2(-240.0, -112.0), 480.0, 11, Color("#94a3b8"))
	_draw_label("Wizard v2 48->40", Vector2(-225.0, -42.0), 90.0, 8, Color("#cbd5e1"))
	_draw_label("OLD Bubble Bevel", Vector2(-140.0, -42.0), 90.0, 8, Color("#fca5a5"))
	_draw_label("BUG 32->30", Vector2(-45.0, -42.0), 90.0, 8, Color("#cbd5e1"))
	_draw_label("CRP 32->22.5", Vector2(40.0, -42.0), 90.0, 8, Color("#cbd5e1"))
	_draw_label("Quick Save 24px", Vector2(125.0, -42.0), 90.0, 8, Color("#cbd5e1"))

	_draw_label(
		"AFTER (Multi-Layer 3D Part Normals + Cel Bands + Metallic + Emissive)",
		Vector2(-245.0, -24.0),
		490.0,
		10,
		Color("#48f5ff")
	)
	_draw_label("IDLE (6f)", Vector2(-224.0, 48.0), 64.0, 8, Color("#e2e8f0"))
	_draw_label("WALK (8f)", Vector2(-160.0, 48.0), 64.0, 8, Color("#e2e8f0"))
	_draw_label("CAST (4f)", Vector2(-96.0, 48.0), 64.0, 8, Color("#e2e8f0"))
	_draw_label("HIT (2f)", Vector2(-32.0, 48.0), 64.0, 8, Color("#e2e8f0"))
	_draw_label("?SYNTAX 2x", Vector2(36.0, 48.0), 64.0, 8, Color("#39ff14"))
	_draw_label("FLIP", Vector2(92.0, 48.0), 44.0, 8, Color("#39ff14"))
	_draw_label("POP-UP 1x", Vector2(134.0, 48.0), 60.0, 8, Color("#fde047"))
	_draw_label("FLIP", Vector2(184.0, 48.0), 40.0, 8, Color("#fde047"))

	_draw_label("GeoCities Shrine", Vector2(-210.0, 122.0), 140.0, 8, Color("#ff4fd8"))
	_draw_label("QUICK SAVE 32x32 (spin + drop + pillar)", Vector2(-96.0, 122.0), 210.0, 8, Color("#fca5a5"))

	# Subtle indicator for orbiting cyan light so lighting direction is easy to verify
	if orbit_light != null:
		_label_node.draw_circle(orbit_light.position, 4.0, Color("#48f5ff"))
		_label_node.draw_arc(orbit_light.position, 7.0, 0.0, TAU, 16, Color(0.28, 0.96, 1.0, 0.65), 1.0)
