extends Node2D
## Root gameplay controller managing Phase 1 core vertical slice states, combat loop, HUD, and overlays.

enum GameState {
	TITLE,
	PLAYING,
	PAUSED,
	LEVEL_UP,
	GAME_OVER,
}

const ARENA_HALF_SIZE: Vector2 = Vector2(960.0, 960.0)
const LANDSCAPE_BASE_SIZE: Vector2i = Vector2i(800, 450)
const PORTRAIT_BASE_SIZE: Vector2i = Vector2i(450, 800)

var _state: GameState = GameState.TITLE
var _elapsed_seconds: float = 0.0
var _kills: int = 0
var _upgrade_manager := UpgradeManager.new()
var _current_choices: Array[Dictionary] = []

@onready var xp_manager: XpManager = $XpManager
@onready var enemy_manager: EnemyManager = $EnemyManager
@onready var weapon_system: WeaponSystem = $WeaponSystem
@onready var player: Player = $Player
@onready var camera: Camera2D = $Player/Camera2D
@onready var vfx_manager: VfxManager = $VfxManager
@onready var joystick: TouchJoystick = $CanvasLayer/TouchJoystick

@onready var xp_bar: ProgressBar = $CanvasLayer/XpProgressBar
@onready var hp_label: Label = $CanvasLayer/HudMargin/HudVBox/RowTop/HpLabel
@onready var timer_label: Label = $CanvasLayer/HudMargin/HudVBox/RowTop/TimerLabel
@onready var level_label: Label = $CanvasLayer/HudMargin/HudVBox/RowTop/LevelLabel
@onready var weapons_label: Label = $CanvasLayer/HudMargin/HudVBox/RowBottom/WeaponsLabel
@onready var meta_label: Label = $CanvasLayer/HudMargin/HudVBox/RowBottom/MetaLabel

@onready var title_overlay: ColorRect = $CanvasLayer/TitleOverlay
@onready var start_button: Button = $CanvasLayer/TitleOverlay/Center/Panel/VBox/StartButton
@onready var pause_overlay: ColorRect = $CanvasLayer/PauseOverlay
@onready var resume_button: Button = $CanvasLayer/PauseOverlay/Center/Panel/VBox/ResumeButton
@onready var level_up_overlay: ColorRect = $CanvasLayer/LevelUpOverlay
@onready var upgrade_cards_box: VBoxContainer = $CanvasLayer/LevelUpOverlay/Center/Panel/VBox/UpgradeCardsBox
@onready var game_over_overlay: ColorRect = $CanvasLayer/GameOverOverlay
@onready var game_over_stats: Label = $CanvasLayer/GameOverOverlay/Center/Panel/VBox/StatsLabel
@onready var restart_button: Button = $CanvasLayer/GameOverOverlay/Center/Panel/VBox/RestartButton


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_load_data()
	_connect_signals()
	get_viewport().size_changed.connect(_on_viewport_size_changed)
	_on_viewport_size_changed()
	_enter_state(GameState.TITLE)


func _physics_process(delta: float) -> void:
	if _state != GameState.PLAYING or get_tree().paused:
		return

	_elapsed_seconds += delta
	player.touch_input = joystick.output_vector

	var visible_half: Vector2 = _get_visible_half_extents()
	enemy_manager.step_enemies(delta, _elapsed_seconds, player, visible_half, ARENA_HALF_SIZE)
	weapon_system.step_weapons(delta, player, enemy_manager, vfx_manager)
	xp_manager.update_orbs(delta, player.global_position, player.pickup_radius_multiplier)
	_update_hud()


func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("pause"):
		if _state == GameState.PLAYING:
			_enter_state(GameState.PAUSED)
		elif _state == GameState.PAUSED:
			_enter_state(GameState.PLAYING)
		return

	if _state == GameState.LEVEL_UP and event is InputEventKey:
		var key_ev: InputEventKey = event as InputEventKey
		if key_ev.pressed and not key_ev.echo:
			if key_ev.keycode == KEY_1 and _current_choices.size() >= 1:
				_select_upgrade(0)
			elif key_ev.keycode == KEY_2 and _current_choices.size() >= 2:
				_select_upgrade(1)
			elif key_ev.keycode == KEY_3 and _current_choices.size() >= 3:
				_select_upgrade(2)


func _load_data() -> void:
	var weapons_data: Dictionary = DataLoader.load_json_dict("res://data/weapons.json")
	var enemies_data: Dictionary = DataLoader.load_json_dict("res://data/enemies.json")
	var upgrades_data: Dictionary = DataLoader.load_json_dict("res://data/upgrades.json")
	weapon_system.configure(weapons_data)
	enemy_manager.configure(enemies_data)
	_upgrade_manager.configure(upgrades_data)


func _connect_signals() -> void:
	enemy_manager.enemy_killed.connect(_on_enemy_killed)
	xp_manager.xp_collected.connect(_on_xp_collected)
	player.health_changed.connect(_on_player_health_changed)
	player.xp_changed.connect(_on_player_xp_changed)
	player.leveled_up.connect(_on_player_leveled_up)
	player.died.connect(_on_player_died)


func _start_new_run() -> void:
	_elapsed_seconds = 0.0
	_kills = 0
	_current_choices.clear()
	joystick.reset()
	vfx_manager.clear_all()
	xp_manager.clear_all()
	enemy_manager.reset()
	_upgrade_manager.reset()
	player.reset_for_run()
	weapon_system.reset_for_run()
	camera.reset_smoothing()
	_update_hud()
	_enter_state(GameState.PLAYING)


func _enter_state(next_state: GameState) -> void:
	_state = next_state
	title_overlay.visible = (next_state == GameState.TITLE)
	pause_overlay.visible = (next_state == GameState.PAUSED)
	level_up_overlay.visible = (next_state == GameState.LEVEL_UP)
	game_over_overlay.visible = (next_state == GameState.GAME_OVER)
	get_tree().paused = (next_state != GameState.PLAYING)

	if next_state != GameState.PLAYING:
		joystick.reset()

	match next_state:
		GameState.TITLE:
			start_button.grab_focus()
		GameState.PAUSED:
			resume_button.grab_focus()
		GameState.LEVEL_UP:
			_populate_upgrade_cards()
		GameState.GAME_OVER:
			_update_game_over_summary()
			restart_button.grab_focus()


func _populate_upgrade_cards() -> void:
	for child in upgrade_cards_box.get_children():
		child.queue_free()

	_current_choices = _upgrade_manager.roll_choices(3, weapon_system)
	for i in range(_current_choices.size()):
		var upg: Dictionary = _current_choices[i]
		var cat: String = str(upg.get("category", "passive"))
		var badge: String = "[NEW]" if cat == "weapon_unlock" else ("[WPN]" if cat == "weapon_upgrade" else "[STAT]")
		var btn := Button.new()
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.custom_minimum_size = Vector2(290.0, 46.0)
		btn.add_theme_font_size_override("font_size", 13)
		btn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		btn.text = "[%d] %s %s — %s" % [
			i + 1,
			badge,
			str(upg.get("name", "Upgrade")),
			str(upg.get("description", "")),
		]
		btn.pressed.connect(_select_upgrade.bind(i))
		upgrade_cards_box.add_child(btn)
		if i == 0:
			btn.call_deferred("grab_focus")


func _select_upgrade(index: int) -> void:
	if _state != GameState.LEVEL_UP or index < 0 or index >= _current_choices.size():
		return
	var chosen: Dictionary = _current_choices[index]
	_upgrade_manager.apply_upgrade(chosen, player, weapon_system)
	_current_choices.clear()
	_update_hud()

	var has_more_levels: bool = player.consume_pending_level_up()
	if has_more_levels:
		_populate_upgrade_cards()
	else:
		_enter_state(GameState.PLAYING)


func _update_hud() -> void:
	hp_label.text = "HP %d/%d" % [int(ceil(player.health)), int(ceil(player.max_health))]
	timer_label.text = _format_time(_elapsed_seconds)
	level_label.text = "Lv %d | %d Kills" % [player.level, _kills]
	weapons_label.text = weapon_system.get_hud_summary()
	var ver: String = str(ProjectSettings.get_setting("application/config/version", "0.1.0"))
	meta_label.text = "v%s | %d active" % [ver, enemy_manager.enemies.size()]


func _update_game_over_summary() -> void:
	game_over_stats.text = "Time Survived: %s\nLevel Reached: %d\nBugs Squashed: %d\nBuild: %s" % [
		_format_time(_elapsed_seconds),
		player.level,
		_kills,
		weapon_system.get_hud_summary(),
	]


func _format_time(seconds: float) -> String:
	var total: int = int(seconds)
	return "%02d:%02d" % [total / 60, total % 60]


func _get_visible_half_extents() -> Vector2:
	var vp_size: Vector2 = get_viewport().get_visible_rect().size
	var z: Vector2 = camera.zoom
	return Vector2(vp_size.x / maxf(0.1, z.x), vp_size.y / maxf(0.1, z.y)) * 0.5


func _on_viewport_size_changed() -> void:
	# Mirror logical base resolution between Landscape (800x450) and Portrait (450x800)
	# so HUD typography, modals, and 32x32 sprites stay balanced in both orientations.
	var win: Window = get_window()
	if win == null:
		return
	var win_size: Vector2i = win.size
	if win_size.x <= 0 or win_size.y <= 0:
		return
	var is_portrait: bool = win_size.y > win_size.x
	var target_scale_size: Vector2i = PORTRAIT_BASE_SIZE if is_portrait else LANDSCAPE_BASE_SIZE
	if win.content_scale_size != target_scale_size:
		win.content_scale_size = target_scale_size
	camera.zoom = Vector2.ONE


func _on_enemy_killed(enemy_pos: Vector2, xp_value: float, _enemy_id: String, _color: Color) -> void:
	_kills += 1
	xp_manager.spawn_orb(enemy_pos, xp_value)


func _on_xp_collected(amount: float) -> void:
	player.gain_xp(amount)


func _on_player_health_changed(_current: float, _maximum: float) -> void:
	_update_hud()


func _on_player_xp_changed(current_xp: float, required_xp: float, _current_level: int) -> void:
	xp_bar.max_value = maxf(1.0, required_xp)
	xp_bar.value = clampf(current_xp, 0.0, xp_bar.max_value)


func _on_player_leveled_up(_new_level: int) -> void:
	if _state == GameState.PLAYING:
		_enter_state(GameState.LEVEL_UP)


func _on_player_died() -> void:
	_enter_state(GameState.GAME_OVER)


func _on_start_button_pressed() -> void:
	_start_new_run()


func _on_pause_button_pressed() -> void:
	if _state == GameState.PLAYING:
		_enter_state(GameState.PAUSED)


func _on_resume_button_pressed() -> void:
	if _state == GameState.PAUSED:
		_enter_state(GameState.PLAYING)


func _on_restart_button_pressed() -> void:
	_start_new_run()
