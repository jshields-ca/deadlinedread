class_name SpriteCache
extends RefCounted
## Static texture cache for 32x32 Neon Pixel Art sprites, biome tiles, and UI icons.

const ENEMY_SHEET_PATHS: Dictionary = {
	"standard": "res://assets/sprites/enemy_syntax_error_sheet.png",
	"mutated": "res://assets/sprites/enemy_melissa_macro_sheet.png",
	"creep": "res://assets/sprites/enemy_popup_ad_sheet.png",
	"tank": "res://assets/sprites/enemy_table_golem_sheet.png",
	"scope_creep_large": "res://assets/sprites/enemy_scope_creep_large_v2_sheet.png",
	"scope_creep_medium": "res://assets/sprites/enemy_scope_creep_medium_v2_sheet.png",
	"scope_creep_small": "res://assets/sprites/enemy_scope_creep_small_v2_sheet.png",
	"buffer_overflow": "res://assets/sprites/enemy_morris_worm_sheet.png",
	"buffer_overflow_fragment": "res://assets/sprites/enemy_morris_segment_sheet.png",
	"feature_request": "res://assets/sprites/enemy_feature_request_v2_sheet.png",
}

const PROP_PATHS: Dictionary = {
	"blueprint": "res://assets/props/prop_pillar_blueprint.png",
	"code": "res://assets/props/prop_rack_code.png",
	"circuit": "res://assets/props/prop_capacitor_circuit.png",
	"geocities": "res://assets/props/prop_shrine_geocities.png",
	"crate": "res://assets/props/prop_crate.png",
	"crate_sheet": "res://assets/props/prop_crate_sheet.png",
	"barricade": "res://assets/props/prop_barricade_construction.png",
	"console_wide": "res://assets/props/prop_console_wide.png",
	"hub_round": "res://assets/props/prop_hub_round.png",
}

const PICKUP_PATHS: Dictionary = {
	"quick_save": "res://assets/sprites/pickup_quick_save.png",
	"green_tea": "res://assets/sprites/pickup_green_tea.png",
	"espresso": "res://assets/sprites/pickup_espresso.png",
	"magnet": "res://assets/sprites/pickup_magnet.png",
	"construction": "res://assets/sprites/pickup_construction.png",
	"marquee": "res://assets/sprites/pickup_marquee.png",
	"purge": "res://assets/sprites/pickup_purge.png",
	"chest": "res://assets/sprites/pickup_chest.png",
}

const PICKUP_SHEET_PATHS: Dictionary = {
	"quick_save": "res://assets/sprites/pickup_quick_save_sheet.png",
	"green_tea": "res://assets/sprites/pickup_green_tea_sheet.png",
	"espresso": "res://assets/sprites/pickup_espresso_sheet.png",
	"magnet": "res://assets/sprites/pickup_magnet_sheet.png",
	"construction": "res://assets/sprites/pickup_construction_sheet.png",
	"marquee": "res://assets/sprites/pickup_marquee_sheet.png",
	"purge": "res://assets/sprites/pickup_purge_sheet.png",
	"chest": "res://assets/sprites/pickup_chest_sheet.png",
}

const PIXEL_SHADER_PATH: String = "res://assets/shaders/pixel_sprite.gdshader"

const UPGRADE_ICON_PATHS: Dictionary = {
	"homing": "res://assets/ui/icon_homing.png",
	"orbiting": "res://assets/ui/icon_orbiting.png",
	"pulse": "res://assets/ui/icon_pulse.png",
	"codespray": "res://assets/ui/icon_codespray.png",
	"git_revert": "res://assets/ui/icon_git_revert.png",
	"firewall": "res://assets/ui/icon_firewall.png",
	"gc_drone": "res://assets/ui/icon_gc_drone.png",
	"evolution": "res://assets/ui/icon_evolution.png",
	"hp_up": "res://assets/ui/icon_hp.png",
	"speed_up": "res://assets/ui/icon_speed.png",
	"global_damage_up": "res://assets/ui/icon_damage.png",
	"xp_gain_up": "res://assets/ui/icon_xp.png",
	"pickup_radius_up": "res://assets/ui/icon_pickup.png",
	"armor_regen": "res://assets/ui/icon_armor.png",
}

static var _textures: Dictionary = {}
static var _lit_textures: Dictionary = {}
static var _pixel_materials: Dictionary = {}
static var _pixel_shader: Shader = null


static func get_tex(path: String) -> Texture2D:
	if _textures.has(path):
		return _textures[path] as Texture2D
	if not ResourceLoader.exists(path):
		return null
	var tex: Texture2D = load(path) as Texture2D
	_textures[path] = tex
	return tex


static func has_normal(path: String) -> bool:
	if path.is_empty():
		return false
	return ResourceLoader.exists(path.replace(".png", "_n.png"))


static func get_lit_tex(path: String) -> Texture2D:
	if _lit_textures.has(path):
		return _lit_textures[path] as Texture2D
	var diffuse: Texture2D = get_tex(path)
	if diffuse == null:
		return null
	var n_path: String = path.replace(".png", "_n.png")
	if ResourceLoader.exists(n_path):
		var normal_tex: Texture2D = get_tex(n_path)
		if normal_tex != null:
			var ct := CanvasTexture.new()
			ct.diffuse_texture = diffuse
			ct.normal_texture = normal_tex
			_lit_textures[path] = ct
			return ct
	_lit_textures[path] = diffuse
	return diffuse


static func get_lit_tex_custom(diffuse_path: String, normal_path: String) -> Texture2D:
	var key: String = "%s|%s" % [diffuse_path, normal_path]
	if _lit_textures.has(key):
		return _lit_textures[key] as Texture2D
	var diffuse: Texture2D = get_tex(diffuse_path)
	if diffuse == null:
		return null
	if not normal_path.is_empty() and ResourceLoader.exists(normal_path):
		var normal_tex: Texture2D = get_tex(normal_path)
		if normal_tex != null:
			var ct := CanvasTexture.new()
			ct.diffuse_texture = diffuse
			ct.normal_texture = normal_tex
			_lit_textures[key] = ct
			return ct
	_lit_textures[key] = diffuse
	return diffuse


static func get_emissive_tex(path: String) -> Texture2D:
	if path.is_empty():
		return null
	var e_path: String = path.replace(".png", "_e.png")
	if not ResourceLoader.exists(e_path):
		return null
	return get_tex(e_path)


static func get_pixel_material(use_normal: bool, gain: float = 1.0) -> ShaderMaterial:
	var key: String = "%s_%.2f" % [str(use_normal), gain]
	if _pixel_materials.has(key):
		return _pixel_materials[key] as ShaderMaterial
	if _pixel_shader == null and ResourceLoader.exists(PIXEL_SHADER_PATH):
		_pixel_shader = load(PIXEL_SHADER_PATH) as Shader
	var sm := ShaderMaterial.new()
	sm.shader = _pixel_shader
	sm.set_shader_parameter("use_normal_map", use_normal)
	sm.set_shader_parameter("use_cel_steps", false)
	sm.set_shader_parameter("use_material_mask", false)
	sm.set_shader_parameter("light_gain", gain)
	_pixel_materials[key] = sm
	return sm


static func get_multilayer_material(path: String, gain: float = 0.72, cel_steps: bool = true) -> ShaderMaterial:
	var key: String = "ml_%s_%.2f_%s" % [path, gain, str(cel_steps)]
	if _pixel_materials.has(key):
		return _pixel_materials[key] as ShaderMaterial
	if _pixel_shader == null and ResourceLoader.exists(PIXEL_SHADER_PATH):
		_pixel_shader = load(PIXEL_SHADER_PATH) as Shader
	var sm := ShaderMaterial.new()
	sm.shader = _pixel_shader
	sm.set_shader_parameter("use_normal_map", has_normal(path))
	sm.set_shader_parameter("use_cel_steps", cel_steps)
	sm.set_shader_parameter("light_gain", gain)
	var m_path: String = path.replace(".png", "_m.png")
	if ResourceLoader.exists(m_path):
		var m_tex: Texture2D = get_tex(m_path)
		if m_tex != null:
			sm.set_shader_parameter("use_material_mask", true)
			sm.set_shader_parameter("material_mask", m_tex)
	_pixel_materials[key] = sm
	return sm


static func get_enemy_sheet_path(enemy_id: String) -> String:
	return str(ENEMY_SHEET_PATHS.get(enemy_id, ENEMY_SHEET_PATHS["standard"]))


static func get_enemy_sheet(enemy_id: String) -> Texture2D:
	return get_lit_tex(get_enemy_sheet_path(enemy_id))


static func get_upgrade_icon(upgrade: Dictionary) -> Texture2D:
	if str(upgrade.get("category", "")) == "weapon_evolution":
		return get_tex(str(UPGRADE_ICON_PATHS["evolution"]))
	var weapon_id: String = str(upgrade.get("weapon_id", ""))
	if not weapon_id.is_empty() and UPGRADE_ICON_PATHS.has(weapon_id):
		return get_tex(str(UPGRADE_ICON_PATHS[weapon_id]))
	var uid: String = str(upgrade.get("id", ""))
	if UPGRADE_ICON_PATHS.has(uid):
		return get_tex(str(UPGRADE_ICON_PATHS[uid]))
	return null


static func get_prop_tex(prop_id: String) -> Texture2D:
	var path: String = str(PROP_PATHS.get(prop_id, PROP_PATHS["blueprint"]))
	return get_tex(path)


static func get_pickup_tex(pickup_id: String) -> Texture2D:
	if not PICKUP_PATHS.has(pickup_id):
		return null
	return get_tex(str(PICKUP_PATHS[pickup_id]))


static func get_pickup_sheet_path(pickup_id: String) -> String:
	if not PICKUP_SHEET_PATHS.has(pickup_id):
		return ""
	return str(PICKUP_SHEET_PATHS[pickup_id])


static func get_pickup_sheet(pickup_id: String) -> Texture2D:
	var path: String = get_pickup_sheet_path(pickup_id)
	if path.is_empty():
		return null
	return get_lit_tex(path)


static func get_pickup_emissive(pickup_id: String) -> Texture2D:
	var path: String = get_pickup_sheet_path(pickup_id)
	if path.is_empty():
		return null
	return get_emissive_tex(path)


static func get_shadow_tex() -> Texture2D:
	return get_tex("res://assets/sprites/shadow_ellipse.png")
