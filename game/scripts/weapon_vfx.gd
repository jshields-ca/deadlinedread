class_name WeaponVfx
extends RefCounted
## High-impact visual renderers, ribbon trails, and punchy SFX helpers for all 7 Evolved Weapons.


static func push_trail(arr: Array, pos: Vector2, max_pts: int) -> void:
	arr.append(pos)
	while arr.size() > max_pts:
		arr.remove_at(0)


static func draw_ribbon(
	canvas: CanvasItem,
	trail: Array,
	outer_col: Color,
	mid_col: Color,
	base_w: float
) -> void:
	var n: int = trail.size()
	if n < 2:
		return
	for i in range(n - 1):
		var a: Vector2 = trail[i] as Vector2
		var b: Vector2 = trail[i + 1] as Vector2
		var t: float = float(i + 1) / float(n - 1)
		var c_out := Color(outer_col.r, outer_col.g, outer_col.b, outer_col.a * t)
		var c_mid := Color(mid_col.r, mid_col.g, mid_col.b, mid_col.a * t)
		var c_core := Color(1.0, 1.0, 1.0, 0.96 * t)
		canvas.draw_line(a, b, c_out, base_w * 2.1 * t)
		canvas.draw_line(a, b, c_mid, base_w * 1.15 * t)
		canvas.draw_line(a, b, c_core, maxf(1.2, base_w * 0.45 * t))


static func draw_projectile(
	canvas: CanvasItem,
	p: Dictionary,
	tex_tracer: Texture2D,
	tex_spray: Texture2D
) -> void:
	if bool(p.get("evolved", false)):
		draw_evolved_projectile(canvas, p)
		return
	var pos: Vector2 = p["pos"] as Vector2
	var vel: Vector2 = p["vel"] as Vector2
	var is_homing: bool = bool(p["homing"])
	var streak_col: Color = p["color"] as Color
	var back_dir: Vector2 = -vel.normalized() if vel.length_squared() > 1.0 else Vector2.LEFT
	var streak_len: float = 16.0 if is_homing else 10.0
	canvas.draw_line(pos, pos + back_dir * streak_len, Color(streak_col.r, streak_col.g, streak_col.b, 0.45), 2.0)
	var tex: Texture2D = tex_tracer if is_homing else tex_spray
	if tex != null:
		var sz: float = 14.0 if is_homing else 10.0
		canvas.draw_set_transform(pos, vel.angle(), Vector2.ONE)
		canvas.draw_texture_rect(tex, Rect2(-sz * 0.5, -sz * 0.5, sz, sz), false)
		canvas.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	else:
		canvas.draw_circle(pos, float(p["radius"]), p["color"] as Color)


static func draw_evolved_projectile(canvas: CanvasItem, p: Dictionary) -> void:
	var pos: Vector2 = p["pos"] as Vector2
	var vel: Vector2 = p["vel"] as Vector2
	var trail: Array = p.get("trail", []) as Array
	var back_dir: Vector2 = -vel.normalized() if vel.length_squared() > 1.0 else Vector2.LEFT

	if bool(p["homing"]):
		# Root Cause Laser: blazing curved golden-white plasma rail-spear
		if trail.size() >= 2:
			draw_ribbon(canvas, trail, Color(1.0, 0.62, 0.0, 0.36), Color(1.0, 0.9, 0.0, 0.84), 5.4)
		else:
			canvas.draw_line(pos, pos + back_dir * 38.0, Color(1.0, 0.62, 0.0, 0.42), 9.0)
			canvas.draw_line(pos, pos + back_dir * 32.0, Color(1.0, 0.94, 0.25, 0.9), 4.2)
		canvas.draw_set_transform(pos, vel.angle(), Vector2.ONE)
		var outer_pts := PackedVector2Array([
			Vector2(15.0, 0.0), Vector2(0.0, 6.5), Vector2(-13.0, 0.0), Vector2(0.0, -6.5)
		])
		var mid_pts := PackedVector2Array([
			Vector2(13.0, 0.0), Vector2(1.0, 4.2), Vector2(-10.0, 0.0), Vector2(1.0, -4.2)
		])
		var core_pts := PackedVector2Array([
			Vector2(11.0, 0.0), Vector2(2.0, 2.0), Vector2(-7.0, 0.0), Vector2(2.0, -2.0)
		])
		canvas.draw_colored_polygon(outer_pts, Color(1.0, 0.62, 0.0, 0.55))
		canvas.draw_colored_polygon(mid_pts, Color("#ffe600"))
		canvas.draw_colored_polygon(core_pts, Color.WHITE)
		# Incandescent 4-point star flare at spear tip
		canvas.draw_line(Vector2(10.0, -7.5), Vector2(10.0, 7.5), Color(1.0, 1.0, 0.85, 0.92), 1.8)
		canvas.draw_line(Vector2(4.0, 0.0), Vector2(17.5, 0.0), Color.WHITE, 2.0)
		canvas.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	else:
		# Prod Hotfix Cannon: superheated cyan-magenta plasma chevron slug
		if trail.size() >= 2:
			draw_ribbon(canvas, trail, Color(0.0, 0.75, 1.0, 0.34), Color(0.5, 0.97, 1.0, 0.85), 3.8)
		else:
			canvas.draw_line(pos, pos + back_dir * 28.0, Color(0.0, 0.75, 1.0, 0.45), 6.0)
		canvas.draw_set_transform(pos, vel.angle(), Vector2.ONE)
		var outer_chev := PackedVector2Array([
			Vector2(10.0, 0.0), Vector2(-4.0, 5.2), Vector2(-8.0, 0.0), Vector2(-4.0, -5.2)
		])
		var mid_chev := PackedVector2Array([
			Vector2(8.0, 0.0), Vector2(-3.0, 3.2), Vector2(-5.0, 0.0), Vector2(-3.0, -3.2)
		])
		canvas.draw_colored_polygon(outer_chev, Color("#ff2e97"))
		canvas.draw_colored_polygon(mid_chev, Color("#7ef7ff"))
		canvas.draw_line(Vector2(-3.0, 0.0), Vector2(8.5, 0.0), Color.WHITE, 2.0)
		canvas.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)


static func draw_evolved_pulse(canvas: CanvasItem, origin: Vector2, rad: float, progress: float) -> void:
	var fade: float = 1.0 - progress * 0.45
	canvas.draw_circle(origin, rad, Color(1.0, 0.18, 0.59, 0.22 * fade))
	canvas.draw_arc(origin, rad, 0.0, TAU, 44, Color(1.0, 0.18, 0.59, 0.95 * fade), 5.5)
	canvas.draw_arc(origin, rad * 0.78, 0.0, TAU, 38, Color(1.0, 0.9, 0.15, 0.92 * fade), 3.5)
	canvas.draw_arc(origin, rad * 0.54, 0.0, TAU, 32, Color(1.0, 1.0, 1.0, 0.85 * fade), 2.2)
	var spin_off: float = progress * 1.4
	for k in range(12):
		var ang: float = spin_off + (float(k) / 12.0) * TAU
		var dir: Vector2 = Vector2.from_angle(ang)
		var col := Color(1.0, 0.9, 0.15, 0.8 * fade) if k % 2 == 0 else Color(1.0, 0.2, 0.72, 0.78 * fade)
		canvas.draw_line(origin + dir * (rad * 0.2), origin + dir * rad, col, 2.0)


static func draw_orbiting(
	canvas: CanvasItem,
	positions: Array[Vector2],
	center: Vector2,
	inner_r: float,
	inner_count: int,
	orb_tex: Texture2D,
	evolved: bool
) -> void:
	if positions.is_empty():
		return
	if not evolved:
		var base_col := Color("#7fd8ff")
		if positions.size() >= 2:
			for idx in range(positions.size()):
				var nxt: int = (idx + 1) % positions.size()
				if positions[idx].distance_squared_to(positions[nxt]) < 26000.0:
					canvas.draw_line(positions[idx], positions[nxt], Color(0.5, 0.85, 1.0, 0.22), 1.5)
		for orb_pos in positions:
			if orb_tex != null:
				canvas.draw_texture_rect(orb_tex, Rect2(orb_pos - Vector2(9.0, 9.0), Vector2(18.0, 18.0)), false)
			else:
				canvas.draw_circle(orb_pos, 8.0, base_col)
		return

	# CSS Grid Fortress: dual hard-light geometric rail rings + diamond barrier crystals
	canvas.draw_arc(center, inner_r, 0.0, TAU, 40, Color(0.28, 0.96, 1.0, 0.55), 2.2)
	canvas.draw_arc(center, inner_r + 34.0, 0.0, TAU, 48, Color(1.0, 0.9, 0.15, 0.62), 2.4)
	_draw_ring_chords(canvas, positions, 0, inner_count, Color(0.28, 0.96, 1.0, 0.45))
	_draw_ring_chords(canvas, positions, inner_count, positions.size() - inner_count, Color(1.0, 0.9, 0.15, 0.52))

	for idx in range(positions.size()):
		var op: Vector2 = positions[idx]
		var is_outer: bool = idx >= inner_count
		var rcol := Color("#ffe600") if is_outer else Color("#48f5ff")
		canvas.draw_circle(op, 15.5, Color(rcol.r, rcol.g, rcol.b, 0.26))
		var d_pts := PackedVector2Array([
			op + Vector2(0.0, -13.0), op + Vector2(13.0, 0.0),
			op + Vector2(0.0, 13.0), op + Vector2(-13.0, 0.0),
		])
		canvas.draw_colored_polygon(d_pts, Color(rcol.r, rcol.g, rcol.b, 0.52))
		if orb_tex != null:
			var tint := Color(1.15, 1.0, 0.55, 1.0) if is_outer else Color(0.85, 1.15, 1.2, 1.0)
			canvas.draw_texture_rect(orb_tex, Rect2(op - Vector2(11.0, 11.0), Vector2(22.0, 22.0)), false, tint)
		var core := PackedVector2Array([
			op + Vector2(0.0, -5.0), op + Vector2(5.0, 0.0),
			op + Vector2(0.0, 5.0), op + Vector2(-5.0, 0.0),
		])
		canvas.draw_colored_polygon(core, Color.WHITE)


static func draw_evolved_boomerang(canvas: CanvasItem, b: Dictionary, tex: Texture2D) -> void:
	var pos: Vector2 = b["pos"] as Vector2
	var spin: float = float(b["spin"])
	var trail: Array = b.get("trail", []) as Array
	draw_ribbon(canvas, trail, Color(1.0, 0.37, 0.0, 0.36), Color(1.0, 0.9, 0.0, 0.82), 4.6)
	canvas.draw_circle(pos, 24.0, Color(1.0, 0.52, 0.0, 0.22))
	canvas.draw_arc(pos, 24.5, spin, spin + PI * 1.55, 22, Color(1.0, 0.37, 0.0, 0.92), 4.0)
	canvas.draw_arc(pos, 19.5, spin + 0.6, spin + PI * 2.0, 20, Color("#ffe600"), 3.2)
	canvas.draw_arc(pos, 15.0, -spin * 1.3, -spin * 1.3 + PI * 1.2, 16, Color.WHITE, 2.0)
	if tex != null:
		canvas.draw_set_transform(pos, spin, Vector2.ONE)
		canvas.draw_texture_rect(tex, Rect2(-19.0, -19.0, 38.0, 38.0), false, Color(1.25, 1.15, 0.5, 1.0))
		canvas.draw_set_transform(Vector2.ZERO, 0.0, Vector2.ONE)
	canvas.draw_circle(pos, 5.5, Color(1.0, 1.0, 0.9, 0.92))


static func draw_firewall_mesh(canvas: CanvasItem, tiles: Array[Dictionary], anim_time: float) -> void:
	var n: int = tiles.size()
	if n < 2:
		return
	var max_sq: float = 92.0 * 92.0
	for i in range(n):
		if not bool(tiles[i]["evolved"]):
			continue
		var p1: Vector2 = tiles[i]["pos"] as Vector2
		for j in range(i + 1, n):
			if not bool(tiles[j]["evolved"]):
				continue
			var p2: Vector2 = tiles[j]["pos"] as Vector2
			if p1.distance_squared_to(p2) <= max_sq:
				var pulse: float = 0.72 + 0.28 * sin(anim_time * 18.0 + float(i + j))
				canvas.draw_line(p1, p2, Color(1.0, 0.12, 0.48, 0.36 * pulse), 4.5)
				canvas.draw_line(p1, p2, Color(1.0, 0.9, 0.15, 0.82 * pulse), 1.6)


static func draw_evolved_drone(
	canvas: CanvasItem,
	dr: Dictionary,
	draw_pos: Vector2,
	tex: Texture2D,
	anim_time: float
) -> void:
	var trail: Array = dr.get("trail", []) as Array
	draw_ribbon(canvas, trail, Color(0.22, 1.0, 0.12, 0.36), Color(1.0, 0.92, 0.18, 0.8), 3.8)
	var anchor: Vector2 = dr.get("anchor_pos", draw_pos) as Vector2
	var is_ret: bool = bool(dr.get("returning", false))
	var tether_col := Color(0.28, 0.96, 1.0, 0.36) if is_ret else Color(0.22, 1.0, 0.18, 0.14)
	canvas.draw_line(anchor, draw_pos, tether_col, 1.8 if is_ret else 1.1)

	var spin: float = anim_time * 4.8 + float(dr.get("orbit_phase", 0.0))
	canvas.draw_circle(draw_pos, 20.0, Color(0.22, 1.0, 0.18, 0.24))
	canvas.draw_arc(draw_pos, 20.0, spin, spin + PI * 0.65, 12, Color("#39ff14"), 2.4)
	canvas.draw_arc(draw_pos, 20.0, spin + PI, spin + PI * 1.65, 12, Color("#39ff14"), 2.4)
	canvas.draw_arc(draw_pos, 15.0, -spin * 1.3, -spin * 1.3 + PI * 0.8, 12, Color("#ffe600"), 1.8)
	if tex != null:
		var fh: float = maxf(1.0, float(tex.get_height()))
		var fcount: int = maxi(1, int(round(float(tex.get_width()) / fh)))
		var fw: float = float(tex.get_width()) / float(fcount)
		var fidx: int = int(anim_time * 12.0) % fcount
		var src := Rect2(float(fidx) * fw, 0.0, fw, fh)
		var sz: float = 34.0
		canvas.draw_texture_rect_region(
			tex,
			Rect2(draw_pos - Vector2(sz, sz) * 0.5, Vector2(sz, sz)),
			src,
			Color(1.05, 1.2, 0.9, 1.0)
		)
	else:
		canvas.draw_circle(draw_pos, 13.0, Color("#39ff14"))


static func play_fire_sfx(audio: AudioManager, weapon_id: String, evolved: bool) -> void:
	var boost: float = 1.6 if evolved else 0.0
	match weapon_id:
		"homing":
			if evolved:
				audio.play_sfx("tracer_evo_fire", randf_range(0.92, 1.04), -2.5)
			else:
				audio.play_sfx("tracer_fire", randf_range(0.94, 1.08), -4.5)
		"codespray":
			var p: float = randf_range(0.78, 0.90) if evolved else randf_range(0.92, 1.06)
			audio.play_sfx("codespray_fire", p, -2.0 + boost)
		"pulse":
			var p: float = randf_range(0.75, 0.85) if evolved else randf_range(0.95, 1.05)
			audio.play_sfx("pulse_fire", p, -2.0 + boost)
		"git_revert":
			var p: float = randf_range(0.80, 0.92) if evolved else randf_range(0.94, 1.08)
			audio.play_sfx("boomerang", p, -2.0 + boost)
		"firewall":
			var p: float = randf_range(0.82, 0.96) if evolved else randf_range(0.9, 1.12)
			audio.play_sfx("firewall", p, -6.0 + boost)
		"gc_drone":
			var p: float = randf_range(0.84, 0.96) if evolved else randf_range(0.96, 1.12)
			audio.play_sfx("drone_zap", p, -5.0 + boost)


static func trigger_evolution_celebration(
	vfx: VfxManager,
	audio: AudioManager,
	enemy_manager: EnemyManager,
	pos: Vector2,
	evolved_name: String
) -> void:
	vfx.add_evolution_burst(pos)
	vfx.add_callout(pos, "EVOLVED: %s!" % evolved_name.to_upper(), Color("#ffe600"))
	audio.play_sfx("weapon_evolve", 1.0, 1.5)
	push_back_enemies(enemy_manager, pos, 155.0, 260.0)


static func push_back_enemies(
	enemy_manager: EnemyManager,
	origin: Vector2,
	radius: float,
	strength: float
) -> void:
	var nearby: Array[Enemy] = enemy_manager.get_enemies_in_radius(origin, radius)
	for enemy in nearby:
		if not is_instance_valid(enemy) or enemy.knockback_immune:
			continue
		var dir: Vector2 = enemy.global_position - origin
		var push_dir: Vector2 = dir.normalized() if dir.length_squared() > 0.01 else Vector2.RIGHT
		enemy.knockback_vel += push_dir * strength


static func _draw_ring_chords(
	canvas: CanvasItem,
	positions: Array[Vector2],
	start_idx: int,
	count: int,
	col: Color
) -> void:
	if count < 2:
		return
	for i in range(count):
		var a: Vector2 = positions[start_idx + i]
		var b: Vector2 = positions[start_idx + ((i + 1) % count)]
		canvas.draw_line(a, b, col, 2.0)
