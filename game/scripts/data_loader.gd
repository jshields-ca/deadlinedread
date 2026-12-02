class_name DataLoader
extends RefCounted
## Utility for loading JSON configuration tables from res://data/.


static func load_json_dict(path: String) -> Dictionary:
	if not FileAccess.file_exists(path):
		push_error("DataLoader: missing JSON file at %s" % path)
		return {}
	var text: String = FileAccess.get_file_as_string(path)
	var parsed: Variant = JSON.parse_string(text)
	if parsed is Dictionary:
		return parsed
	push_error("DataLoader: invalid JSON object at %s" % path)
	return {}
