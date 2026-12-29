class_name BossManager
extends Node2D
## Manages 5:00 Legacy Monolith mini-boss, 10:00 Friday 5PM Prod Deploy final boss, hazards, and chests.

signal boss_spawned(boss_id: String, boss_name: String, max_hp: float)
signal boss_hp_changed(boss_name: String, hp: float, max_hp: float)
signal boss_defeated(boss_id: String, boss_name: String, pos: Vector2)
signal boss_slam_impact(pos: Vector2)
signal chest_collected(pos: Vector2)

const CHEST_PICKUP_RADIUS: float = 28.0
const BOSS_BULLET_RADIUS: float = 6.0

var _bosses: Array[Dictionary] = []
var _hazards: Array[Dictionary] = []
var _bullets: Array[Dictionary] = []
var _chests: Array[Dictionary] = []
var _anim_time: float = 0.0
var _tex_monolith: Texture2D = null
var _tex_monolith_raw: Texture2D = null
var _tex_monolith_e: Texture2D = null
var _tex_prod_deploy: Texture2D = null
var _tex_prod_deploy_raw: Texture2D = null
var _tex_prod_deploy_e: Texture2D = null
var _tex_chest: Texture2D = null
var _tex_chest_e: Texture2D = null
var _boss_y2k_node: Node2D = null
var _boss_love_node: Node2D = null
var _chest_lit_node: Node2D = null
var _boss_emissive_node: Node2D = null


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_PAUSABLE
	texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	material = SpriteCache.get_pixel_material(false)
	var y2k_path: String = "res://assets/sprites/boss_monolith_sheet.png"
	var love_path: String = "res://assets/sprites/boss_prod_deploy_sheet.png"
	var chest_path: String = SpriteCache.get_pickup_sheet_path("chest")
	_tex_monolith = SpriteCache.get_lit_tex(y2k_path)
	_tex_monolith_raw = SpriteCache.get_tex(y2k_path)
	_tex_monolith_e = SpriteCache.get_emissive_tex(y2k_path)
	_tex_prod_deploy = SpriteCache.get_lit_tex(love_path)
	_tex_prod_deploy_raw = SpriteCache.get_tex(love_path)
	_tex_prod_deploy_e = SpriteCache.get_emissive_tex(love_path)
	_tex_chest = SpriteCache.get_pickup_sheet("chest")
	if _tex_chest == null:
		_tex_chest = SpriteCache.get_pickup_tex("chest")
	_tex_chest_e = SpriteCache.get_pickup_emissive("chest")

	_boss_y2k_node = Node2D.new()
	_boss_y2k_node.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_boss_y2k_node.material = SpriteCache.get_multilayer_material(y2k_path, 0.72, true)
	_boss_y2k_node.draw.connect(_draw_boss_y2k)
	add_child(_boss_y2k_node)

	_boss_love_node = Node2D.new()
	_boss_love_node.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_boss_love_node.material = SpriteCache.get_multilayer_material(love_path, 0.72, true)
	_boss_love_node.draw.connect(_draw_boss_love)
	add_child(_boss_love_node)

	_chest_lit_node = Node2D.new()
	_chest_lit_node.texture_filter = CanvasItem.TEXTURE_FILTER_LINEAR
	_chest_lit_node.material = SpriteCache.get_multilayer_material(chest_path, 0.72, true)
	_chest_lit_node.draw.connect(_draw_chests_lit)
	add_child(_chest_lit_node)

	_boss_emissive_node = Node2D.new()
	_boss_emissive_node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	var em_mat := CanvasItemMaterial.new()
	em_mat.light_mode = CanvasItemMaterial.LIGHT_MODE_UNSHADED
	_boss_emissive_node.material = em_mat
	_boss_emissive_node.draw.connect(_draw_boss_emissives)
	add_child(_boss_emissive_node)


func _redraw_all() -> void:
	queue_redraw()
	if _boss_y2k_node != null:
		_boss_y2k_node.queue_redraw()
	if _boss_love_node != null:
		_boss_love_node.queue_redraw()
	if _chest_lit_node != null:
		_chest_lit_node.queue_redraw()
	if _boss_emissive_node != null:
		_boss_emissive_node.queue_redraw()


func reset() -> void:
	_bosses.clear()
	_hazards.clear()
	_bullets.clear()
	_chests.clear()
	_anim_time = 0.0
	_redraw_all()


func has_active_boss() -> bool:
	return not _bosses.is_empty()


func spawn_boss(
	boss_id: String,
	player_pos: Vector2,
	visible_half: Vector2,
	arena_half_size: Vector2
) -> void:
	var ang: float = randf() * TAU
	var dist: float = maxf(visible_half.x, visible_half.y) + 44.0
	var raw: Vector2 = player_pos + Vector2.from_angle(ang) * dist
	var spawn_pos := Vector2(
		clampf(raw.x, -arena_half_size.x + 48.0, arena_half_size.x - 48.0),
		clampf(raw.y, -arena_half_size.y + 48.0, arena_half_size.y - 48.0)
	)

	var boss_name: String = "Y2K MILLENNIUM BUG"
	var max_hp: float = 2800.0
	var speed: float = 52.0
	var radius: float = 28.0
	var contact_dmg: float = 24.0
	if boss_id == "prod_deploy":
		boss_name = "ILOVEYOU.VBS OVERLORD"
		max_hp = 7500.0
		speed = 64.0
		radius = 30.0
		contact_dmg = 28.0

	_bosses.append({
		"id": boss_id,
		"name": boss_name,
		"pos": spawn_pos,
		"hp": max_hp,
		"max_hp": max_hp,
		"speed": speed,
		"radius": radius,
		"contact_dmg": contact_dmg,
		"facing_left": false,
		"flash": 0.0,
		"atk_timer": 2.0,
		"sec_timer": 4.0,
		"dash_timer": 5.5,
		"dash_rem": 0.0,
		"dash_dir": Vector2.RIGHT,
		"spiral_angle": 0.0,
	})
	boss_spawned.emit(boss_id, boss_name, max_hp)
	boss_hp_changed.emit(boss_name, max_hp, max_hp)
	_redraw_all()


func find_closest_boss_pos(origin: Vector2, max_range: float = INF) -> Vector2:
	var best := Vector2.INF
	var best_sq: float = max_range * max_range if max_range < INF else INF
	for b in _bosses:
		var pos: Vector2 = b["pos"] as Vector2
		var d_sq: float = origin.distance_squared_to(pos)
		if d_sq < best_sq:
			best_sq = d_sq
			best = pos
	return best


func damage_bosses_in_radius(center: Vector2, radius: float, amount: float, vfx: VfxManager) -> bool:
	if _bosses.is_empty():
		return false
	var hit_any: bool = false
	var i: int = _bosses.size() - 1
	while i >= 0:
		var b: Dictionary = _bosses[i]
		var bpos: Vector2 = b["pos"] as Vector2
		var total_r: float = radius + float(b["radius"])
		if center.distance_squared_to(bpos) <= total_r * total_r:
			hit_any = true
			_apply_damage_to_boss(i, amount, vfx)
		i -= 1
	if hit_any:
		_redraw_all()
	return hit_any


func damage_all_bosses(amount: float, vfx: VfxManager) -> void:
	var i: int = _bosses.size() - 1
	while i >= 0:
		_apply_damage_to_boss(i, amount, vfx)
		i -= 1
	_redraw_all()


func step_bosses(
	delta: float,
	player: Player,
	enemy_manager: EnemyManager,
	vfx: VfxManager,
	arena_half_size: Vector2
) -> void:
	if _bosses.is_empty() and _hazards.is_empty() and _bullets.is_empty() and _chests.is_empty():
		return
	_anim_time += delta
	_step_boss_entities(delta, player, enemy_manager, arena_half_size)
	_step_hazards(delta, player, vfx)
	_step_bullets(delta, player, arena_half_size)
	_step_chests(player)
	_redraw_all()


func _apply_damage_to_boss(idx: int, amount: float, vfx: VfxManager) -> void:
	if idx < 0 or idx >= _bosses.size():
		return
	var b: Dictionary = _bosses[idx]
	var bpos: Vector2 = b["pos"] as Vector2
	b["hp"] = maxf(0.0, float(b["hp"]) - amount)
	b["flash"] = 0.08
	if vfx != null:
		vfx.add_hit_sparks(bpos, Color("#ff6b00"))
		vfx.add_damage_number(bpos, amount, Color("#ffe600"))

	var bname: String = str(b["name"])
	var b_id: String = str(b["id"])
	var cur_hp: float = float(b["hp"])
	var max_hp: float = float(b["max_hp"])
	boss_hp_changed.emit(bname, cur_hp, max_hp)

	if cur_hp <= 0.0:
		_bosses.remove_at(idx)
		if vfx != null:
			vfx.add_tank_shockwave(bpos, Color("#ff3b3b"))
			vfx.add_death_burst(bpos, Color("#fbbf24"))
		if b_id == "legacy_monolith":
			_chests.append({"pos": bpos, "phase": randf() * TAU})
		boss_defeated.emit(b_id, bname, bpos)


func _step_boss_entities(
	delta: float,
	player: Player,
	enemy_manager: EnemyManager,
	arena_half_size: Vector2
) -> void:
	for b in _bosses:
		var bpos: Vector2 = b["pos"] as Vector2
		var to_p: Vector2 = player.global_position - bpos
		if absf(to_p.x) > 6.0:
			b["facing_left"] = to_p.x < 0.0

		var phase2: bool = float(b["hp"]) <= float(b["max_hp"]) * 0.5
		var spd: float = float(b["speed"]) * (1.22 if phase2 else 1.0)
		if float(b["dash_rem"]) > 0.0:
			b["dash_rem"] = maxf(0.0, float(b["dash_rem"]) - delta)
			bpos += (b["dash_dir"] as Vector2) * 245.0 * delta
		elif to_p.length_squared() > 1.0:
			bpos += to_p.normalized() * spd * delta

		bpos = Vector2(
			clampf(bpos.x, -arena_half_size.x + 32.0, arena_half_size.x - 32.0),
			clampf(bpos.y, -arena_half_size.y + 32.0, arena_half_size.y - 32.0)
		)
		b["pos"] = bpos
		b["flash"] = maxf(0.0, float(b["flash"]) - delta)

		var hit_d: float = float(b["radius"]) + player.hit_radius
		if bpos.distance_squared_to(player.global_position) < hit_d * hit_d:
			player.take_damage(float(b["contact_dmg"]))

		if str(b["id"]) == "legacy_monolith":
			_step_monolith_ai(b, delta, player, enemy_manager, phase2)
		else:
			_step_prod_deploy_ai(b, delta, player, phase2)


func _step_monolith_ai(
	b: Dictionary,
	delta: float,
	player: Player,
	enemy_manager: EnemyManager,
	phase2: bool
) -> void:
	b["atk_timer"] = float(b["atk_timer"]) - delta
	if float(b["atk_timer"]) <= 0.0:
		b["atk_timer"] = 3.2 if phase2 else 4.2
		_hazards.append({
			"pos": player.global_position,
			"radius": 68.0,
			"delay": 1.25,
			"age": 0.0,
			"damage": 26.0,
			"color": Color("#f97316"),
		})

	b["sec_timer"] = float(b["sec_timer"]) - delta
	if float(b["sec_timer"]) <= 0.0:
		b["sec_timer"] = 6.5 if phase2 else 8.0
		var bpos: Vector2 = b["pos"] as Vector2
		for i in range(4):
			var ang: float = (float(i) / 4.0) * TAU + randf_range(-0.2, 0.2)
			var m_type: String = "creep" if i < 3 else "standard"
			enemy_manager.spawn_enemy_at(m_type, bpos + Vector2.from_angle(ang) * 44.0)


func _step_prod_deploy_ai(b: Dictionary, delta: float, player: Player, phase2: bool) -> void:
	b["atk_timer"] = float(b["atk_timer"]) - delta
	if float(b["atk_timer"]) <= 0.0:
		b["atk_timer"] = 2.0 if phase2 else 2.8
		var count: int = 14 if phase2 else 10
		var base_ang: float = float(b["spiral_angle"])
		b["spiral_angle"] = base_ang + 0.35
		var bpos: Vector2 = b["pos"] as Vector2
		for i in range(count):
			var ang: float = base_ang + (float(i) / float(count)) * TAU
			_bullets.append({
				"pos": bpos,
				"vel": Vector2.from_angle(ang) * (195.0 if phase2 else 170.0),
				"damage": 16.0,
				"age": 0.0,
			})

	b["sec_timer"] = float(b["sec_timer"]) - delta
	if float(b["sec_timer"]) <= 0.0:
		b["sec_timer"] = 3.5 if phase2 else 4.8
		var drops: int = 3 if phase2 else 2
		for d_idx in range(drops):
			var off := Vector2.ZERO if d_idx == 0 else Vector2.from_angle(randf() * TAU) * randf_range(65.0, 125.0)
			_hazards.append({
				"pos": player.global_position + off,
				"radius": 56.0,
				"delay": 1.3,
				"age": 0.0,
				"damage": 26.0,
				"color": Color("#ff1e42"),
			})

	b["dash_timer"] = float(b["dash_timer"]) - delta
	if float(b["dash_timer"]) <= 0.0:
		b["dash_timer"] = 5.2 if phase2 else 6.8
		var dir: Vector2 = (player.global_position - (b["pos"] as Vector2)).normalized()
		b["dash_dir"] = dir if dir.length_squared() > 0.01 else Vector2.RIGHT
		b["dash_rem"] = 0.55


func _step_hazards(delta: float, player: Player, vfx: VfxManager) -> void:
	var i: int = _hazards.size() - 1
	while i >= 0:
		var hz: Dictionary = _hazards[i]
		hz["age"] = float(hz["age"]) + delta
		if float(hz["age"]) >= float(hz["delay"]):
			var hpos: Vector2 = hz["pos"] as Vector2
			var rad: float = float(hz["radius"])
			if vfx != null:
				vfx.add_tank_shockwave(hpos, hz["color"] as Color)
			boss_slam_impact.emit(hpos)
			if player.global_position.distance_squared_to(hpos) <= (rad + player.hit_radius) * (rad + player.hit_radius):
				player.take_damage(float(hz["damage"]))
			_hazards.remove_at(i)
		i -= 1


func _step_bullets(delta: float, player: Player, arena_half_size: Vector2) -> void:
	var hit_r_sq: float = (BOSS_BULLET_RADIUS + player.hit_radius) * (BOSS_BULLET_RADIUS + player.hit_radius)
	var i: int = _bullets.size() - 1
	while i >= 0:
		var blt: Dictionary = _bullets[i]
		var pos: Vector2 = (blt["pos"] as Vector2) + (blt["vel"] as Vector2) * delta
		blt["pos"] = pos
		blt["age"] = float(blt["age"]) + delta
		var out_bounds: bool = absf(pos.x) > arena_half_size.x + 60.0 or absf(pos.y) > arena_half_size.y + 60.0
		if pos.distance_squared_to(player.global_position) <= hit_r_sq:
			player.take_damage(float(blt["damage"]))
			_bullets.remove_at(i)
		elif out_bounds or float(blt["age"]) >= 5.5:
			_bullets.remove_at(i)
		i -= 1


func _step_chests(player: Player) -> void:
	var pick_sq: float = CHEST_PICKUP_RADIUS * CHEST_PICKUP_RADIUS
	var i: int = _chests.size() - 1
	while i >= 0:
		var cpos: Vector2 = _chests[i]["pos"] as Vector2
		if player.global_position.distance_squared_to(cpos) <= pick_sq:
			_chests.remove_at(i)
			chest_collected.emit(cpos)
		i -= 1


func _draw() -> void:
	# Telegraphed AoE hazards
	for hz in _hazards:
		var pos: Vector2 = hz["pos"] as Vector2
		var rad: float = float(hz["radius"])
		var pct: float = clampf(float(hz["age"]) / maxf(0.1, float(hz["delay"])), 0.0, 1.0)
		var col: Color = hz["color"] as Color
		draw_circle(pos, rad, Color(col.r, col.g, col.b, 0.14))
		draw_circle(pos, rad * pct, Color(col.r, col.g, col.b, 0.28))
		draw_arc(pos, rad, 0.0, TAU, 32, Color(col.r, col.g, col.b, 0.9), 2.5)
		# Subtle Win95 Error Pop-Up title bar accent on top rim of hazard ring
		var bar_pos: Vector2 = pos + Vector2(-18.0, -rad - 8.0)
		draw_rect(Rect2(bar_pos, Vector2(36.0, 7.0)), Color("#0b1d4a"), true)
		draw_rect(Rect2(bar_pos, Vector2(36.0, 7.0)), Color(col.r, col.g, col.b, 0.85), false, 1.0)
		draw_rect(Rect2(bar_pos + Vector2(2.0, 2.0), Vector2(3.0, 3.0)), Color("#ffe600"), true)
		draw_rect(Rect2(bar_pos + Vector2(31.0, 2.0), Vector2(3.0, 3.0)), Color("#ff4d4d"), true)

	# Boss Upgrade Chests (animated 32x32 x 8 sheet + golden vertical light pillar)
	var shadow_tex: Texture2D = SpriteCache.get_shadow_tex()
	for chest in _chests:
		var cpos: Vector2 = chest["pos"] as Vector2
		var phase: float = float(chest["phase"])
		var bob: float = roundf(sin(_anim_time * 4.0 + phase) * 3.0)
		var draw_p: Vector2 = cpos + Vector2(0.0, bob)
		var p_pts := PackedVector2Array([
			Vector2(cpos.x - 6.0, cpos.y + 8.0),
			Vector2(cpos.x + 6.0, cpos.y + 8.0),
			Vector2(cpos.x + 6.0, cpos.y - 46.0),
			Vector2(cpos.x - 6.0, cpos.y - 46.0),
		])
		var p_cols := PackedColorArray([
			Color(1.0, 0.84, 0.2, 0.38),
			Color(1.0, 0.84, 0.2, 0.38),
			Color(1.0, 0.84, 0.2, 0.0),
			Color(1.0, 0.84, 0.2, 0.0),
		])
		draw_polygon(p_pts, p_cols)
		if shadow_tex != null:
			var s_scale: float = 1.0 - bob * 0.04
			draw_texture_rect(
				shadow_tex,
				Rect2(cpos + Vector2(-16.0 * s_scale, 8.0), Vector2(32.0 * s_scale, 12.0 * s_scale)),
				false,
				Color(1.0, 1.0, 1.0, 0.85)
			)
		else:
			draw_circle(cpos + Vector2(0.0, 11.0), 11.0, Color(0.0, 0.0, 0.0, 0.35))
		draw_circle(draw_p, 19.0, Color(1.0, 0.82, 0.15, 0.2))
		draw_arc(draw_p, 19.0, 0.0, TAU, 24, Color(1.0, 0.85, 0.2, 0.85), 2.0)

	# Boss ground & cast shadows + Phase 2 aura rings (lit 64x64 sprites draw on multi-layer child nodes)
	for b in _bosses:
		var pos: Vector2 = b["pos"] as Vector2
		var rad: float = float(b["radius"])
		var phase2: bool = float(b["hp"]) <= float(b["max_hp"]) * 0.5
		if shadow_tex != null:
			draw_texture_rect(
				shadow_tex,
				Rect2(pos + Vector2(-36.0, 19.0), Vector2(76.0, 26.0)),
				false,
				Color(1.0, 1.0, 1.0, 0.9)
			)
		else:
			draw_circle(pos + Vector2(0.0, rad * 0.85), rad * 0.95, Color(0.0, 0.0, 0.0, 0.42))
		var raw_sheet: Texture2D = _tex_monolith_raw if str(b["id"]) == "legacy_monolith" else _tex_prod_deploy_raw
		if raw_sheet != null:
			var fh: float = maxf(1.0, float(raw_sheet.get_height()))
			var f_cnt: int = maxi(1, int(round(float(raw_sheet.get_width()) / fh)))
			var f_idx: int = int(_anim_time * 8.0) % f_cnt
			var fw: float = float(raw_sheet.get_width()) / float(f_cnt)
			var src := Rect2(float(f_idx) * fw, 0.0, fw, fh)
			var sx: float = -1.0 if bool(b["facing_left"]) else 1.0
			var cast_xform := Transform2D(
				Vector2(sx, 0.0),
				Vector2(-0.22, -0.26),
				pos + Vector2(4.0, 29.0)
			)
			draw_set_transform_matrix(cast_xform)
			draw_texture_rect_region(raw_sheet, Rect2(-32.0, -60.0, 64.0, 64.0), src, Color(0.02, 0.02, 0.06, 0.30))
			draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		if phase2:
			draw_arc(pos, rad + 8.0, 0.0, TAU, 28, Color(1.0, 0.15, 0.45, 0.65), 2.5)

	# Boss Error-500 bullets
	for blt in _bullets:
		var pos: Vector2 = blt["pos"] as Vector2
		draw_circle(pos, BOSS_BULLET_RADIUS + 2.0, Color(1.0, 0.15, 0.35, 0.35))
		draw_circle(pos, BOSS_BULLET_RADIUS, Color("#ff1e42"))
		draw_circle(pos, 2.5, Color("#ffe600"))


func _draw_boss_group(target: Node2D, match_id: String, sheet: Texture2D) -> void:
	if target == null:
		return
	for b in _bosses:
		if str(b["id"]) != match_id:
			continue
		var pos: Vector2 = b["pos"] as Vector2
		var rad: float = float(b["radius"])
		var tint: Color = Color(2.4, 2.4, 2.4, 1.0) if float(b["flash"]) > 0.0 else Color.WHITE
		if sheet != null:
			var fh: float = maxf(1.0, float(sheet.get_height()))
			var frame_count: int = maxi(1, int(round(float(sheet.get_width()) / fh)))
			var frame_idx: int = int(_anim_time * 8.0) % frame_count
			var fw: float = float(sheet.get_width()) / float(frame_count)
			var src := Rect2(float(frame_idx) * fw, 0.0, fw, fh)
			var bob: float = roundf(sin(_anim_time * 5.0) * 1.5)
			var sx: float = -1.0 if bool(b["facing_left"]) else 1.0
			target.draw_set_transform(pos, 0.0, Vector2(sx, 1.0))
			target.draw_texture_rect_region(sheet, Rect2(-32.0, -32.0 + bob, 64.0, 64.0), src, tint)
			target.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
		else:
			target.draw_circle(pos, rad, Color("#ff1e42"))


func _draw_boss_y2k() -> void:
	_draw_boss_group(_boss_y2k_node, "legacy_monolith", _tex_monolith)


func _draw_boss_love() -> void:
	_draw_boss_group(_boss_love_node, "prod_deploy", _tex_prod_deploy)


func _draw_chests_lit() -> void:
	if _chest_lit_node == null:
		return
	for chest in _chests:
		var cpos: Vector2 = chest["pos"] as Vector2
		var phase: float = float(chest["phase"])
		var bob: float = roundf(sin(_anim_time * 4.0 + phase) * 3.0)
		var draw_p: Vector2 = cpos + Vector2(0.0, bob)
		if _tex_chest != null:
			if _tex_chest.get_width() >= 256:
				var c_idx: int = int(_anim_time * 10.0 + phase) % 8
				var c_src := Rect2(float(c_idx * 32), 0.0, 32.0, 32.0)
				_chest_lit_node.draw_texture_rect_region(
					_tex_chest,
					Rect2(draw_p - Vector2(16.0, 16.0), Vector2(32.0, 32.0)),
					c_src
				)
			else:
				_chest_lit_node.draw_texture_rect(
					_tex_chest,
					Rect2(draw_p - Vector2(14.0, 14.0), Vector2(28.0, 28.0)),
					false
				)
		else:
			_chest_lit_node.draw_rect(Rect2(draw_p - Vector2(12.0, 10.0), Vector2(24.0, 20.0)), Color("#fbbf24"), true)


func _draw_boss_emissives() -> void:
	if _boss_emissive_node == null:
		return
	for b in _bosses:
		var em_sheet: Texture2D = _tex_monolith_e if str(b["id"]) == "legacy_monolith" else _tex_prod_deploy_e
		if em_sheet == null:
			continue
		var pos: Vector2 = b["pos"] as Vector2
		var fh: float = maxf(1.0, float(em_sheet.get_height()))
		var frame_count: int = maxi(1, int(round(float(em_sheet.get_width()) / fh)))
		var frame_idx: int = int(_anim_time * 8.0) % frame_count
		var fw: float = float(em_sheet.get_width()) / float(frame_count)
		var src := Rect2(float(frame_idx) * fw, 0.0, fw, fh)
		var bob: float = roundf(sin(_anim_time * 5.0) * 1.5)
		var sx: float = -1.0 if bool(b["facing_left"]) else 1.0
		var tint: Color = Color(2.4, 2.4, 2.4, 1.0) if float(b["flash"]) > 0.0 else Color.WHITE
		_boss_emissive_node.draw_set_transform(pos, 0.0, Vector2(sx, 1.0))
		_boss_emissive_node.draw_texture_rect_region(em_sheet, Rect2(-32.0, -32.0 + bob, 64.0, 64.0), src, tint)
		_boss_emissive_node.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	if _tex_chest_e != null:
		for chest in _chests:
			var cpos: Vector2 = chest["pos"] as Vector2
			var phase: float = float(chest["phase"])
			var bob: float = roundf(sin(_anim_time * 4.0 + phase) * 3.0)
			var draw_p: Vector2 = cpos + Vector2(0.0, bob)
			var c_idx: int = int(_anim_time * 10.0 + phase) % 8
			var c_src := Rect2(float(c_idx * 32), 0.0, 32.0, 32.0)
			_boss_emissive_node.draw_texture_rect_region(
				_tex_chest_e,
				Rect2(draw_p - Vector2(16.0, 16.0), Vector2(32.0, 32.0)),
				c_src
			)


func get_glow_points() -> Array[Dictionary]:
	var pts: Array[Dictionary] = []
	for b in _bosses:
		var col := Color("#f97316") if str(b["id"]) == "legacy_monolith" else Color("#ff1e42")
		pts.append({"pos": b["pos"] as Vector2, "radius": 88.0, "color": col, "alpha": 0.42})
	for chest in _chests:
		pts.append({"pos": chest["pos"] as Vector2, "radius": 46.0, "color": Color("#fbbf24"), "alpha": 0.42})
	for hz in _hazards:
		pts.append({
			"pos": hz["pos"] as Vector2,
			"radius": float(hz["radius"]) * 1.4,
			"color": hz["color"] as Color,
			"alpha": 0.28,
		})
	for blt in _bullets:
		pts.append({"pos": blt["pos"] as Vector2, "radius": 20.0, "color": Color("#ff1e42"), "alpha": 0.36})
	return pts
