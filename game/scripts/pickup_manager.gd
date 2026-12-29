class_name PickupManager
extends Node2D
## Manages themed arena powerups (Quick Save, Green Tea, Espresso, Magnet, Construction, Marquee, Purge).

signal pickup_collected(pickup_type: String, pos: Vector2)

const PICKUP_COLLECT_RADIUS: float = 24.0
const MAX_ACTIVE_PICKUPS: int = 6
const PERIODIC_SPAWN_INTERVAL: float = 58.0
const PICKUP_LIFETIME: float = 55.0

const PICKUP_COLORS: Dictionary = {
	"quick_save": Color("#ef4444"),
	"green_tea": Color("#10b981"),
	"espresso": Color("#f59e0b"),
	"magnet": Color("#00e5ff"),
	"construction": Color("#facc15"),
	"marquee": Color("#38bdf8"),
	"purge": Color("#ff3b3b"),
}

const PICKUP_LABELS: Dictionary = {
	"quick_save": "QUICK SAVE",
	"green_tea": "GREEN TEA",
	"espresso": "ESPRESSO",
	"magnet": "DATA PULL",
	"construction": "CONSTRUCTION",
	"marquee": "<MARQUEE>",
	"purge": "SYSTEM PURGE",
}

const MARQUEE_MESSAGES: Array[String] = [
	">>> SYSTEM PATCH v0.4 >>>",
	"*** WELCOME TO THE WEB! ***",
	">>> DOWNLOADING AT 56K... >>>",
	"*** BEST VIEWED IN 800x600 ***",
	">>> NOW CLEARING CACHE... >>>",
]

var _pickups: Array[Dictionary] = []
var _marquees: Array[Dictionary] = []
var _periodic_timer: float = 0.0
var _anim_time: float = 0.0
var _marquee_font: Font = null
var _lit_nodes: Dictionary = {}
var _emissive_node: Node2D = null


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	material = SpriteCache.get_pixel_material(false)
	if ResourceLoader.exists("res://assets/fonts/font_title.tres"):
		_marquee_font = load("res://assets/fonts/font_title.tres") as Font
	elif ResourceLoader.exists("res://assets/fonts/font_hud_bold.tres"):
		_marquee_font = load("res://assets/fonts/font_hud_bold.tres") as Font
	for p_type in PICKUP_COLORS.keys():
		var p_id: String = str(p_type)
		var path: String = SpriteCache.get_pickup_sheet_path(p_id)
		var lit_n := Node2D.new()
		lit_n.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
		lit_n.material = SpriteCache.get_multilayer_material(path, 0.72, true)
		lit_n.draw.connect(_draw_lit_pickups.bind(p_id, lit_n))
		add_child(lit_n)
		_lit_nodes[p_id] = lit_n
	_emissive_node = Node2D.new()
	_emissive_node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var em_mat := CanvasItemMaterial.new()
	em_mat.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	_emissive_node.material = em_mat
	_emissive_node.draw.connect(_draw_pickup_emissives)
	add_child(_emissive_node)


func _redraw_all() -> void:
	queue_redraw()
	for node in _lit_nodes.values():
		var n2d: Node2D = node as Node2D
		if n2d != null:
			n2d.queue_redraw()
	if _emissive_node != null:
		_emissive_node.queue_redraw()


func reset() -> void:
	_pickups.clear()
	_marquees.clear()
	_periodic_timer = 22.0
	_anim_time = 0.0
	for arg in OS.get_cmdline_user_args():
		if arg.strip_edges().to_lower() == "--biome=geocities":
			spawn_pickup(Vector2(96.0, 24.0), "quick_save")
			break
	_redraw_all()


func spawn_pickup(pos: Vector2, pickup_type: String) -> void:
	if _pickups.size() >= MAX_ACTIVE_PICKUPS:
		_pickups.remove_at(0)
	_pickups.append({
		"pos": pos,
		"type": pickup_type,
		"age": 0.0,
		"phase": randf() * TAU,
	})
	_redraw_all()


func spawn_random_pickup(pos: Vector2) -> void:
	var roll: float = randf()
	if roll < 0.22:
		spawn_pickup(pos, "quick_save")
	elif roll < 0.40:
		spawn_pickup(pos, "green_tea")
	elif roll < 0.58:
		spawn_pickup(pos, "espresso")
	elif roll < 0.72:
		spawn_pickup(pos, "magnet")
	elif roll < 0.82:
		spawn_pickup(pos, "construction")
	elif roll < 0.92:
		spawn_pickup(pos, "marquee")
	else:
		spawn_pickup(pos, "purge")


func apply_pickup(p_type: String, pos: Vector2, ctx: Dictionary) -> float:
	## Executes a collected pickup effect and returns recommended screen shake strength.
	var audio: AudioManager = ctx["audio"] as AudioManager
	var player: Player = ctx["player"] as Player
	var vfx: VfxManager = ctx["vfx"] as VfxManager
	var xp_mgr: XpManager = ctx["xp"] as XpManager
	var enemy_mgr: EnemyManager = ctx["enemies"] as EnemyManager
	var boss_mgr: BossManager = ctx["bosses"] as BossManager
	var lighting: LightingLayer = ctx["lighting"] as LightingLayer
	var atmos: ColorRect = ctx["atmos"] as ColorRect
	var vis_half: Vector2 = ctx["vis_half"] as Vector2
	var shake: float = 0.0

	match p_type:
		"quick_save":
			audio.play_sfx("powerup_pickup", 1.08)
			player.heal(35.0)
			lighting.trigger_screen_flash(atmos, Color("#ef4444"), 0.22)
			vfx.add_callout(pos, "QUICK SAVE! +35 HP", Color("#ff6b6b"))
		"green_tea":
			audio.play_sfx("powerup_pickup", 0.92)
			player.apply_green_tea_buff()
			vfx.add_callout(pos, "GREEN TEA! +5 HP/s (8s)", Color("#34d399"))
		"espresso":
			audio.play_sfx("powerup_pickup", 1.18)
			player.apply_espresso_buff()
			vfx.add_callout(pos, "ESPRESSO! +35% SPD +25% FIRE", Color("#fbbf24"))
		"magnet":
			audio.play_sfx("powerup_pickup", 1.15)
			xp_mgr.magnetize_all()
			vfx.add_callout(pos, "DATA PULL! MAGNETIZE XP", Color("#00e5ff"))
		"construction":
			audio.play_sfx("powerup_pickup", 0.85)
			player.apply_construction_buff()
			vfx.add_tank_shockwave(player.global_position, Color("#facc15"))
			vfx.add_callout(pos, "UNDER CONSTRUCTION! SHIELD (6s)", Color("#facc15"))
			shake = 3.5
		"marquee":
			audio.play_sfx("wave_alert", 1.25)
			_spawn_marquee(player.global_position, vis_half)
			vfx.add_callout(pos, "<MARQUEE> SWEEP!", Color("#48f5ff"))
			shake = 4.5
		"purge":
			audio.play_sfx("purge_nuke")
			shake = 8.5
			lighting.trigger_screen_flash(atmos, Color("#ffe8e8"), 0.52)
			vfx.add_tank_shockwave(player.global_position, Color("#ff3b3b"))
			var purged: int = enemy_mgr.damage_all_on_screen(player.global_position, vis_half, 999.0, vfx)
			boss_mgr.damage_all_bosses(180.0, vfx)
			vfx.add_callout(pos, "SYSTEM PURGE! %d CLEARED" % purged, Color("#ff4d4d"))
	return shake


func step_pickups(delta: float, player_pos: Vector2, arena_half_size: Vector2) -> void:
	_anim_time += delta
	_periodic_timer += delta
	if _periodic_timer >= PERIODIC_SPAWN_INTERVAL and _pickups.size() < MAX_ACTIVE_PICKUPS:
		_periodic_timer = 0.0
		var angle: float = randf() * TAU
		var dist: float = randf_range(240.0, 440.0)
		var margin: float = 100.0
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

	_redraw_all()


func step_marquees(
	delta: float,
	enemy_manager: EnemyManager,
	boss_manager: BossManager,
	vfx: VfxManager
) -> void:
	if _marquees.is_empty():
		return
	var i: int = _marquees.size() - 1
	while i >= 0:
		var mq: Dictionary = _marquees[i]
		mq["age"] = float(mq["age"]) + delta
		var dur: float = float(mq["duration"])
		if float(mq["age"]) >= dur:
			_marquees.remove_at(i)
			i -= 1
			continue
		var t: float = float(mq["age"]) / dur
		var cur_x: float = lerpf(float(mq["start_x"]), float(mq["end_x"]), t)
		mq["cur_x"] = cur_x
		var cy: float = float(mq["y"])
		var half_h: float = float(mq["height"]) * 0.5
		var half_w: float = float(mq["width"]) * 0.5
		var hit_ids: Dictionary = mq["hit_ids"] as Dictionary
		for enemy in enemy_manager.enemies.duplicate():
			if not is_instance_valid(enemy):
				continue
			var eid: int = enemy.get_instance_id()
			if hit_ids.has(eid):
				continue
			if absf(enemy.global_position.x - cur_x) <= half_w + enemy.radius:
				if absf(enemy.global_position.y - cy) <= half_h + enemy.radius:
					hit_ids[eid] = true
					enemy_manager.damage_enemy(enemy, 140.0, Vector2(280.0, 0.0), vfx)
		if boss_manager != null and not hit_ids.has(-99):
			if boss_manager.damage_bosses_in_radius(Vector2(cur_x, cy), half_h + 24.0, 90.0, vfx):
				hit_ids[-99] = true
		i -= 1
	_redraw_all()


func get_glow_points() -> Array[Dictionary]:
	var pts: Array[Dictionary] = []
	for item in _pickups:
		var p_type: String = str(item["type"])
		var col: Color = PICKUP_COLORS.get(p_type, Color("#00e5ff")) as Color
		pts.append({"pos": item["pos"] as Vector2, "radius": 34.0, "color": col, "alpha": 0.34})
	for mq in _marquees:
		pts.append({
			"pos": Vector2(float(mq["cur_x"]), float(mq["y"])),
			"radius": 115.0,
			"color": Color("#48f5ff"),
			"alpha": 0.45,
		})
	return pts


func _spawn_marquee(center: Vector2, vis_half: Vector2) -> void:
	var span: float = vis_half.x + 195.0
	var msg: String = MARQUEE_MESSAGES[randi() % MARQUEE_MESSAGES.size()]
	_marquees.append({
		"y": center.y,
		"start_x": center.x - span,
		"end_x": center.x + span,
		"cur_x": center.x - span,
		"width": 324.0,
		"height": 68.0,
		"age": 0.0,
		"duration": 3.6,
		"text": msg,
		"hit_ids": {},
	})
	_redraw_all()


func _pickup_draw_pos(item: Dictionary) -> Vector2:
	var pos: Vector2 = item["pos"] as Vector2
	var age: float = float(item["age"])
	var phase: float = float(item["phase"])
	var bob_y: float = sin(_anim_time * 4.5 + phase) * 3.0
	var drop_y: float = 0.0
	if age < 0.35:
		var t: float = age / 0.35
		if t < 0.65:
			var u: float = t / 0.65
			drop_y = lerpf(-24.0, 0.0, u * u)
		else:
			var u: float = (t - 0.65) / 0.35
			drop_y = -sin(u * PI) * 5.0
	return pos + Vector2(0.0, bob_y + drop_y)


func _is_pickup_blink_hidden(item: Dictionary) -> bool:
	var age: float = float(item["age"])
	return age > PICKUP_LIFETIME - 6.0 and int(age * 10.0) % 2 == 0


func _draw() -> void:
	var shadow_tex: Texture2D = SpriteCache.get_shadow_tex()
	for item in _pickups:
		if _is_pickup_blink_hidden(item):
			continue

		var pos: Vector2 = item["pos"] as Vector2
		var p_type: String = str(item["type"])
		var phase: float = float(item["phase"])
		var bob_y: float = sin(_anim_time * 4.5 + phase) * 3.0
		var draw_pos: Vector2 = _pickup_draw_pos(item)
		var glow_col: Color = PICKUP_COLORS.get(p_type, Color("#00e5ff")) as Color
		var pulse_r: float = 14.0 + sin(_anim_time * 6.0 + phase) * 2.0

		# Vertical gradient light pillar for instant off-center readability
		var p_top: float = pos.y - 40.0
		var p_bot: float = pos.y + 6.0
		var pillar_pts := PackedVector2Array([
			Vector2(pos.x - 5.0, p_bot),
			Vector2(pos.x + 5.0, p_bot),
			Vector2(pos.x + 5.0, p_top),
			Vector2(pos.x - 5.0, p_top),
		])
		var pillar_cols := PackedColorArray([
			Color(glow_col.r, glow_col.g, glow_col.b, 0.35),
			Color(glow_col.r, glow_col.g, glow_col.b, 0.35),
			Color(glow_col.r, glow_col.g, glow_col.b, 0.0),
			Color(glow_col.r, glow_col.g, glow_col.b, 0.0),
		])
		draw_polygon(pillar_pts, pillar_cols)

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

	# Blazing slower 90s scrolling <MARQUEE> + <BLINK> ticker sweep banners
	var font: Font = _marquee_font if _marquee_font != null else ThemeDB.fallback_font
	var blink_hi: bool = int(_anim_time * 6.2) % 2 == 0
	var dash_shift: int = int(_anim_time * 18.0) % 24
	for mq in _marquees:
		var cx: float = float(mq["cur_x"])
		var cy: float = float(mq["y"])
		var w: float = float(mq["width"])
		var h: float = float(mq["height"])
		var rect := Rect2(cx - w * 0.5, cy - h * 0.5, w, h)
		draw_rect(rect.grow(3.0), Color(0.28, 0.96, 1.0, 0.24), true)
		draw_rect(rect, Color(0.04, 0.11, 0.28, 0.90), true)
		# Animated 90s scrolling caution/neon dash borders along top & bottom edges
		var dx: float = -float(dash_shift)
		var seg_idx: int = 0
		while dx < w:
			var x0: float = maxf(rect.position.x, rect.position.x + dx)
			var x1: float = minf(rect.end.x, rect.position.x + dx + 14.0)
			if x1 > x0:
				var seg_col := Color("#ffe600") if (seg_idx % 2 == 0) else Color("#ff2e97")
				draw_rect(Rect2(x0, rect.position.y + 2.0, x1 - x0, 6.0), seg_col, true)
				draw_rect(Rect2(x0, rect.end.y - 8.0, x1 - x0, 6.0), seg_col, true)
			dx += 20.0
			seg_idx += 1
		draw_rect(rect, Color("#48f5ff"), false, 2.5)
		var txt: String = str(mq.get("text", ">>> SYSTEM PATCH v0.4 >>>"))
		var txt_col := Color("#ffe600") if blink_hi else Color.WHITE
		var tpos := Vector2(rect.position.x, cy + 6.0)
		var sh_col := Color(0.02, 0.04, 0.08, 0.95)
		draw_string(font, tpos + Vector2(2.0, 2.0), txt, HORIZONTAL_ALIGNMENT_CENTER, w, 17, sh_col)
		draw_string(font, tpos, txt, HORIZONTAL_ALIGNMENT_CENTER, w, 17, txt_col)


func _draw_lit_pickups(match_type: String, target: Node2D) -> void:
	if target == null:
		return
	var sheet: Texture2D = SpriteCache.get_pickup_sheet(match_type)
	var fallback_tex: Texture2D = SpriteCache.get_pickup_tex(match_type) if sheet == null else null
	var glow_col: Color = PICKUP_COLORS.get(match_type, Color("#00e5ff")) as Color
	for item in _pickups:
		if str(item["type"]) != match_type or _is_pickup_blink_hidden(item):
			continue
		var draw_pos: Vector2 = _pickup_draw_pos(item)
		var phase: float = float(item["phase"])
		if sheet != null:
			var frame_idx: int = int(_anim_time * 10.0 + phase) % 8
			var src := Rect2(float(frame_idx * 32), 0.0, 32.0, 32.0)
			target.draw_texture_rect_region(sheet, Rect2(draw_pos - Vector2(16.0, 16.0), Vector2(32.0, 32.0)), src)
		elif fallback_tex != null:
			target.draw_texture_rect(fallback_tex, Rect2(draw_pos - Vector2(12.0, 12.0), Vector2(24.0, 24.0)), false)
		else:
			target.draw_circle(draw_pos, 9.0, glow_col)


func _draw_pickup_emissives() -> void:
	if _emissive_node == null:
		return
	for item in _pickups:
		if _is_pickup_blink_hidden(item):
			continue
		var p_type: String = str(item["type"])
		var em_sheet: Texture2D = SpriteCache.get_pickup_emissive(p_type)
		if em_sheet == null:
			continue
		var draw_pos: Vector2 = _pickup_draw_pos(item)
		var phase: float = float(item["phase"])
		var frame_idx: int = int(_anim_time * 10.0 + phase) % 8
		var src := Rect2(float(frame_idx * 32), 0.0, 32.0, 32.0)
		_emissive_node.draw_texture_rect_region(em_sheet, Rect2(draw_pos - Vector2(16.0, 16.0), Vector2(32.0, 32.0)), src)
