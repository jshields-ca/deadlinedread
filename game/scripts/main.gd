extends Node2D
## Root gameplay scene for Phase 0 foundation: camera orientation scaling, HUD, and pause flow.

@onready var player: Player = $Player
@onready var camera: Camera2D = $Player/Camera2D
@onready var joystick: TouchJoystick = $CanvasLayer/TouchJoystick
@onready var status_label: Label = $CanvasLayer/TopBar/StatusLabel
@onready var version_label: Label = $CanvasLayer/TopBar/VersionLabel
@onready var pause_overlay: ColorRect = $CanvasLayer/PauseOverlay

var elapsed_seconds: float = 0.0
var weapons_data: Dictionary = {}
var enemies_data: Dictionary = {}
var upgrades_data: Dictionary = {}


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_load_game_data()
	_update_version_banner()
	get_viewport().size_changed.connect(_on_viewport_size_changed)
	_on_viewport_size_changed()
	pause_overlay.visible = false


func _process(delta: float) -> void:
	if get_tree().paused:
		return
	elapsed_seconds += delta
	player.touch_input = joystick.output_vector
	_update_hud()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		_toggle_pause()


func _toggle_pause() -> void:
	var paused_now: bool = not get_tree().paused
	get_tree().paused = paused_now
	pause_overlay.visible = paused_now


func _load_game_data() -> void:
	weapons_data = DataLoader.load_json_dict("res://data/weapons.json")
	enemies_data = DataLoader.load_json_dict("res://data/enemies.json")
	upgrades_data = DataLoader.load_json_dict("res://data/upgrades.json")


func _update_version_banner() -> void:
	var ver: String = str(ProjectSettings.get_setting("application/config/version", "0.1.0"))
	var w_count: int = (weapons_data.get("weapons", {}) as Dictionary).size()
	var e_count: int = (enemies_data.get("enemies", {}) as Dictionary).size()
	version_label.text = "v%s | Data: %dW / %dE" % [ver, w_count, e_count]


func _update_hud() -> void:
	var total_sec: int = int(elapsed_seconds)
	var mins: int = total_sec / 60
	var secs: int = total_sec % 60
	status_label.text = "HP: %d/%d  |  Time: %02d:%02d  |  Pos: (%d, %d)" % [
		int(player.health),
		int(player.max_health),
		mins,
		secs,
		int(player.global_position.x),
		int(player.global_position.y),
	]


func _on_viewport_size_changed() -> void:
	# Adapt camera zoom smoothly for both Landscape and Portrait screens
	var vp_size: Vector2 = get_viewport().get_visible_rect().size
	if vp_size.x <= 0.0 or vp_size.y <= 0.0:
		return
	var is_portrait: bool = vp_size.y > vp_size.x
	var zoom_scalar: float = 0.85 if is_portrait else 1.0
	camera.zoom = Vector2(zoom_scalar, zoom_scalar)


func _on_resume_button_pressed() -> void:
	if get_tree().paused:
		_toggle_pause()
