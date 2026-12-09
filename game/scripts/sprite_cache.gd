class_name SpriteCache
extends RefCounted
## Static texture cache for 32x32 Neon Pixel Art sprites, biome tiles, and UI icons.

const ENEMY_SHEET_PATHS: Dictionary = {
	"standard": "res://assets/sprites/enemy_standard_sheet.png",
	"mutated": "res://assets/sprites/enemy_mutated_sheet.png",
	"creep": "res://assets/sprites/enemy_creep_sheet.png",
	"tank": "res://assets/sprites/enemy_tank_sheet.png",
	"scope_creep_large": "res://assets/sprites/enemy_scope_creep_large_sheet.png",
	"scope_creep_medium": "res://assets/sprites/enemy_scope_creep_medium_sheet.png",
	"scope_creep_small": "res://assets/sprites/enemy_scope_creep_small_sheet.png",
	"buffer_overflow": "res://assets/sprites/enemy_buffer_overflow_sheet.png",
	"buffer_overflow_fragment": "res://assets/sprites/enemy_buffer_overflow_fragment_sheet.png",
	"feature_request": "res://assets/sprites/enemy_feature_request_sheet.png",
}

const PROP_PATHS: Dictionary = {
	"blueprint": "res://assets/props/prop_pillar_blueprint.png",
	"code": "res://assets/props/prop_rack_code.png",
	"circuit": "res://assets/props/prop_capacitor_circuit.png",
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


static func get_tex(path: String) -> Texture2D:
	if _textures.has(path):
		return _textures[path] as Texture2D
	if not ResourceLoader.exists(path):
		return null
	var tex: Texture2D = load(path) as Texture2D
	_textures[path] = tex
	return tex


static func get_enemy_sheet(enemy_id: String) -> Texture2D:
	var path: String = str(ENEMY_SHEET_PATHS.get(enemy_id, ENEMY_SHEET_PATHS["standard"]))
	return get_tex(path)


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


static func get_shadow_tex() -> Texture2D:
	return get_tex("res://assets/sprites/shadow_ellipse.png")
