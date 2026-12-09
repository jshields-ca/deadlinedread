class_name WaveDirector
extends RefCounted
## Scripted 10-minute escalation timeline controlling wave transitions, weights, and burst events.

var _waves: Array[Dictionary] = []
var _current_index: int = -1


func configure(waves_json: Dictionary) -> void:
	_waves.clear()
	var raw: Array = waves_json.get("waves", []) as Array
	for item in raw:
		if item is Dictionary:
			_waves.append(item as Dictionary)
	_current_index = -1


func reset() -> void:
	_current_index = -1


func update(elapsed_time: float) -> Dictionary:
	## Advances wave index when crossing start_sec thresholds; returns transition metadata if changed.
	if _waves.is_empty():
		return {"changed": false}

	var next_idx: int = _current_index
	while next_idx + 1 < _waves.size():
		var candidate: Dictionary = _waves[next_idx + 1]
		if elapsed_time >= float(candidate.get("start_sec", 0.0)):
			next_idx += 1
		else:
			break

	if next_idx != _current_index and next_idx >= 0:
		_current_index = next_idx
		var active: Dictionary = _waves[_current_index]
		return {
			"changed": true,
			"index": _current_index,
			"name": str(active.get("name", "WAVE %d" % (_current_index + 1))),
			"burst_event": str(active.get("burst_event", "")),
		}

	return {"changed": false}


func get_spawn_interval(elapsed_time: float) -> float:
	if _waves.is_empty() or _current_index < 0:
		return maxf(0.35, 1.0 - elapsed_time * 0.0022)
	var base_int: float = float(_waves[_current_index].get("spawn_interval", 0.85))
	# Gently accelerate in endless overtime beyond 10:00
	if elapsed_time > 600.0:
		var overtime_min: float = (elapsed_time - 600.0) / 60.0
		return maxf(0.24, base_int - overtime_min * 0.03)
	return base_int


func pick_weighted_enemy(tank_count: int, max_tanks: int) -> String:
	if _waves.is_empty() or _current_index < 0:
		return "standard"
	var weights: Dictionary = _waves[_current_index].get("weights", {}) as Dictionary
	if weights.is_empty():
		return "standard"

	var total_weight: float = 0.0
	var entries: Array[Dictionary] = []
	for key in weights.keys():
		var enemy_id: String = str(key)
		if enemy_id == "tank" and tank_count >= max_tanks:
			continue
		var w: float = maxf(0.0, float(weights[key]))
		if w > 0.0:
			total_weight += w
			entries.append({"id": enemy_id, "weight": w})

	if total_weight <= 0.0 or entries.is_empty():
		return "standard"

	var roll: float = randf() * total_weight
	var accum: float = 0.0
	for entry in entries:
		accum += float(entry["weight"])
		if roll <= accum:
			return str(entry["id"])
	return str(entries[entries.size() - 1]["id"])


func get_current_wave_name() -> String:
	if _waves.is_empty() or _current_index < 0:
		return "WAVE 1"
	return str(_waves[_current_index].get("name", "WAVE 1"))


func get_scaling(elapsed_time: float) -> Dictionary:
	var hp_m: float = 1.0
	var dmg_m: float = 1.0
	var xp_m: float = 1.0
	if not _waves.is_empty() and _current_index >= 0:
		var w: Dictionary = _waves[_current_index]
		hp_m = float(w.get("hp_mult", 1.0))
		dmg_m = float(w.get("dmg_mult", 1.0))
		xp_m = float(w.get("xp_mult", 1.0))
	if elapsed_time > 600.0:
		var overtime_min: float = (elapsed_time - 600.0) / 60.0
		hp_m += overtime_min * 0.65
		dmg_m += overtime_min * 0.12
		xp_m += overtime_min * 0.25
	return {"hp_mult": hp_m, "dmg_mult": dmg_m, "xp_mult": xp_m}
