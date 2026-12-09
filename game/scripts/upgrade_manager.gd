class_name UpgradeManager
extends RefCounted
## Filters, weights, and applies Level-Up upgrades and Ultimate Evolutions from upgrades.json.

var _all_upgrades: Array = []
var _taken_unique_ids: Dictionary = {}
var _upgrade_stacks: Dictionary = {}


func configure(upgrades_json: Dictionary) -> void:
	_all_upgrades = upgrades_json.get("upgrades", []) as Array


func reset() -> void:
	_taken_unique_ids.clear()
	_upgrade_stacks.clear()


func roll_choices(count: int, weapon_system: WeaponSystem, player: Player = null) -> Array[Dictionary]:
	var pool: Array[Dictionary] = _get_eligible_pool(weapon_system, player)
	var picked: Array[Dictionary] = []

	while picked.size() < count and not pool.is_empty():
		var idx: int = _weighted_pick_index(pool)
		picked.append(pool[idx])
		pool.remove_at(idx)

	if picked.is_empty():
		var fallback: Dictionary = _find_by_id("hp_up")
		if not fallback.is_empty():
			picked.append(fallback)
	return picked


func apply_upgrade(upgrade: Dictionary, player: Player, weapon_system: WeaponSystem) -> void:
	var uid: String = str(upgrade.get("id", ""))
	if bool(upgrade.get("unique", false)):
		_taken_unique_ids[uid] = true
	_upgrade_stacks[uid] = int(_upgrade_stacks.get(uid, 0)) + 1

	var category: String = str(upgrade.get("category", ""))
	match category:
		"passive":
			player.record_passive(uid)
			_apply_passive(upgrade.get("effect", {}) as Dictionary, player)
		"weapon_unlock":
			var w_id: String = str(upgrade.get("weapon_id", ""))
			weapon_system.unlock_weapon(w_id)
		"weapon_upgrade":
			var w_id: String = str(upgrade.get("weapon_id", ""))
			_apply_weapon_upgrade(w_id, upgrade.get("effect", {}) as Dictionary, weapon_system)
		"weapon_evolution":
			var w_id: String = str(upgrade.get("weapon_id", ""))
			weapon_system.evolve_weapon(w_id, str(upgrade.get("name", "")))


func _get_eligible_pool(weapon_system: WeaponSystem, player: Player) -> Array[Dictionary]:
	var eligible: Array[Dictionary] = []
	for raw in _all_upgrades:
		var upg: Dictionary = raw as Dictionary
		if _is_eligible(upg, weapon_system, player):
			eligible.append(upg)
	return eligible


func _is_eligible(upg: Dictionary, weapon_system: WeaponSystem, player: Player) -> bool:
	var uid: String = str(upg.get("id", ""))
	if bool(upg.get("unique", false)) and _taken_unique_ids.has(uid):
		return false
	if upg.has("max_stacks") and int(_upgrade_stacks.get(uid, 0)) >= int(upg["max_stacks"]):
		return false

	var category: String = str(upg.get("category", ""))
	if category == "weapon_unlock":
		var w_id: String = str(upg.get("weapon_id", ""))
		return weapon_system.can_unlock_more() and not weapon_system.has_weapon(w_id)

	if category == "weapon_upgrade":
		var w_id: String = str(upg.get("weapon_id", ""))
		if not weapon_system.has_weapon(w_id):
			return false
		var st: Dictionary = weapon_system.get_state(w_id)
		var eff: Dictionary = upg.get("effect", {}) as Dictionary
		var stat_name: String = str(eff.get("stat", ""))
		if eff.has("max") and float(st.get(stat_name, 0.0)) >= float(eff["max"]):
			return false

	if category == "weapon_evolution":
		var w_id: String = str(upg.get("weapon_id", ""))
		if not weapon_system.has_weapon(w_id) or weapon_system.is_evolved(w_id):
			return false
		var st: Dictionary = weapon_system.get_state(w_id)
		var req_lv: int = int(upg.get("required_level", 4))
		if int(st.get("level", 1)) < req_lv:
			return false
		var req_passive: String = str(upg.get("required_passive", ""))
		if not req_passive.is_empty():
			if player == null or not player.has_passive(req_passive):
				return false

	return true


func _apply_passive(eff: Dictionary, player: Player) -> void:
	var eff_type: String = str(eff.get("type", ""))
	match eff_type:
		"max_health":
			player.heal_and_boost_max_health(float(eff.get("delta", 20.0)))
		"speed_mult":
			player.speed_multiplier = minf(1.65, player.speed_multiplier * float(eff.get("factor", 1.1)))
		"damage_mult":
			player.global_damage_multiplier *= float(eff.get("factor", 1.15))
		"xp_mult":
			player.xp_gain_multiplier *= float(eff.get("factor", 1.1))
		"pickup_mult":
			player.pickup_radius_multiplier *= float(eff.get("factor", 1.2))
		"armor_regen":
			player.add_armor_and_regen(
				float(eff.get("dmg_reduction", 0.12)),
				float(eff.get("regen", 0.6))
			)


func _apply_weapon_upgrade(weapon_id: String, eff: Dictionary, weapon_system: WeaponSystem) -> void:
	var st: Dictionary = weapon_system.get_state(weapon_id)
	if st.is_empty():
		return

	var stat_name: String = str(eff.get("stat", ""))
	if eff.has("value"):
		st[stat_name] = eff["value"]
	elif eff.has("delta"):
		var next_val: float = float(st.get(stat_name, 0.0)) + float(eff["delta"])
		if eff.has("max"):
			next_val = minf(next_val, float(eff["max"]))
		if st.get(stat_name) is int:
			st[stat_name] = int(next_val)
		else:
			st[stat_name] = next_val
	elif eff.has("factor"):
		var scaled: float = float(st.get(stat_name, 1.0)) * float(eff["factor"])
		st[stat_name] = maxf(0.45, scaled) if stat_name == "cooldown_mult" else scaled

	st["level"] = int(st.get("level", 1)) + 1


func _weighted_pick_index(pool: Array[Dictionary]) -> int:
	var total_w: float = 0.0
	for item in pool:
		total_w += maxf(0.05, float(item.get("weight", 1.0)))
	var r: float = randf() * total_w
	var acc: float = 0.0
	for i in range(pool.size()):
		acc += maxf(0.05, float(pool[i].get("weight", 1.0)))
		if r <= acc:
			return i
	return pool.size() - 1


func _find_by_id(target_id: String) -> Dictionary:
	for raw in _all_upgrades:
		var upg: Dictionary = raw as Dictionary
		if str(upg.get("id", "")) == target_id:
			return upg
	return {}
