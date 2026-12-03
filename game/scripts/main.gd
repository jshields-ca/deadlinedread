extends Node2D
## Root gameplay controller managing Phase 2 pixel art, 3 biomes, procedural audio, and combat juice.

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
const SHAKE_DECAY: float = 24.0

var _state: GameState = GameState.TITLE
var _elapsed_seconds: float = 0.0
var _kills: int = 0
var _shake_strength: float = 0.0
var _screen_shake_enabled: bool = true
var _upgrade_manager := UpgradeManager.new()
var _current_choices: Array[Dictionary] = []
var _hud_bold_font: Font = null

@onready var arena_grid: ArenaGrid = $ArenaGrid
@onready var xp_manager: XpManager = $XpManager
@onready var enemy_manager: EnemyManager = $EnemyManager
@onready var weapon_system: WeaponSystem = $WeaponSystem
@onready var player: Player = $Player
@onready var camera: Camera2D = $Player/Camera2D
@onready var vfx_manager: VfxManager = $VfxManager
@onready var audio_manager: AudioManager = $AudioManager
@onready var joystick: TouchJoystick = $CanvasLayer/TouchJoystick

@onready var xp_bar: ProgressBar = $CanvasLayer/XpProgressBar
@onready var xp_label: Label = $CanvasLayer/XpProgressBar/XpLabel
@onready var hp_label: Label = $CanvasLayer/HudMargin/HudVBox/RowTop/HpLabel
@onready var timer_label: Label = $CanvasLayer/HudMargin/HudVBox/RowTop/TimerLabel
@onready var level_label: Label = $CanvasLayer/HudMargin/HudVBox/RowTop/LevelLabel
@onready var weapons_label: Label = $CanvasLayer/HudMargin/HudVBox/RowBottom/WeaponsLabel
@onready var meta_label: Label = $CanvasLayer/HudMargin/HudVBox/RowBottom/MetaLabel

@onready var title_overlay: ColorRect = $CanvasLayer/TitleOverlay
@onready var title_emblem: TextureRect = $CanvasLayer/TitleOverlay/Center/Panel/VBox/Emblem
@onready var start_button: Button = $CanvasLayer/TitleOverlay/Center/Panel/VBox/StartButton
@onready var pause_overlay: ColorRect = $CanvasLayer/PauseOverlay
@onready var resume_button: Button = $CanvasLayer/PauseOverlay/Center/Panel/VBox/ResumeButton
@onready var sfx_slider: HSlider = $CanvasLayer/PauseOverlay/Center/Panel/VBox/SfxRow/SfxSlider
@onready var music_slider: HSlider = $CanvasLayer/PauseOverlay/Center/Panel/VBox/MusicRow/MusicSlider
@onready var mute_check: CheckButton = $CanvasLayer/PauseOverlay/Center/Panel/VBox/MuteCheck
@onready var shake_check: CheckButton = $CanvasLayer/PauseOverlay/Center/Panel/VBox/ShakeCheck
@onready var dmg_nums_check: CheckButton = $CanvasLayer/PauseOverlay/Center/Panel/VBox/DmgNumsCheck
@onready var level_up_overlay: ColorRect = $CanvasLayer/LevelUpOverlay
@onready var upgrade_cards_box: VBoxContainer = $CanvasLayer/LevelUpOverlay/Center/Panel/VBox/UpgradeCardsBox
@onready var game_over_overlay: ColorRect = $CanvasLayer/GameOverOverlay
@onready var game_over_stats: Label = $CanvasLayer/GameOverOverlay/Center/Panel/VBox/StatsLabel
@onready var restart_button: Button = $CanvasLayer/GameOverOverlay/Center/Panel/VBox/RestartButton


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_load_data()
	_connect_signals()
	_setup_title_and_audio_ui()
	get_viewport().size_changed.connect(_on_viewport_size_changed)
	_on_viewport_size_changed()
	_enter_state(GameState.TITLE)


func _process(delta: float) -> void:
	if _shake_strength > 0.05 and _state == GameState.PLAYING and not get_tree().paused:
		camera.offset = Vector2(
			randf_range(-_shake_strength, _shake_strength),
			randf_range(-_shake_strength, _shake_strength)
		)
		_shake_strength = maxf(0.0, _shake_strength - SHAKE_DECAY * delta)
	elif camera.offset != Vector2.ZERO:
		camera.offset = Vector2.ZERO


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
			audio_manager.play_sfx("ui_click")
			_enter_state(GameState.PAUSED)
		elif _state == GameState.PAUSED:
			audio_manager.play_sfx("ui_click")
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


func _setup_title_and_audio_ui() -> void:
	var emblem_tex: Texture2D = SpriteCache.get_tex("res://assets/ui/title_emblem.png")
	if emblem_tex != null:
		title_emblem.texture = emblem_tex
	if ResourceLoader.exists("res://assets/fonts/font_hud_bold.tres"):
		_hud_bold_font = load("res://assets/fonts/font_hud_bold.tres") as Font
	sfx_slider.value = audio_manager.sfx_volume
	music_slider.value = audio_manager.music_volume
	mute_check.button_pressed = audio_manager.muted
	shake_check.button_pressed = _screen_shake_enabled
	dmg_nums_check.button_pressed = vfx_manager.show_damage_numbers


func _connect_signals() -> void:
	enemy_manager.enemy_killed.connect(_on_enemy_killed)
	enemy_manager.enemy_damaged.connect(_on_enemy_damaged)
	enemy_manager.scope_creep_split.connect(_on_scope_creep_split)
	enemy_manager.buffer_overflow_burst.connect(_on_buffer_overflow_burst)
	weapon_system.weapon_fired.connect(_on_weapon_fired)
	weapon_system.shield_hit.connect(_on_shield_hit)
	xp_manager.xp_collected.connect(_on_xp_collected)
	player.health_changed.connect(_on_player_health_changed)
	player.xp_changed.connect(_on_player_xp_changed)
	player.leveled_up.connect(_on_player_leveled_up)
	player.damaged.connect(_on_player_damaged)
	player.died.connect(_on_player_died)


func _start_new_run() -> void:
	_elapsed_seconds = 0.0
	_kills = 0
	_shake_strength = 0.0
	camera.offset = Vector2.ZERO
	_current_choices.clear()
	joystick.reset()
	arena_grid.randomize_biome()
	vfx_manager.clear_all()
	xp_manager.clear_all()
	enemy_manager.reset()
	_upgrade_manager.reset()
	player.reset_for_run()
	weapon_system.reset_for_run()
	camera.reset_smoothing()
	audio_manager.play_biome_music(arena_grid.get_biome_id())
	_update_hud()
	_enter_state(GameState.PLAYING)


func _enter_state(next_state: GameState) -> void:
	_state = next_state
	title_overlay.visible = (next_state == GameState.TITLE)
	pause_overlay.visible = (next_state == GameState.PAUSED)
	level_up_overlay.visible = (next_state == GameState.LEVEL_UP)
	game_over_overlay.visible = (next_state == GameState.GAME_OVER)
	get_tree().paused = (next_state != GameState.PLAYING)
	audio_manager.set_music_ducked(next_state != GameState.PLAYING)

	if next_state != GameState.PLAYING:
		joystick.reset()
		camera.offset = Vector2.ZERO

	match next_state:
		GameState.TITLE:
			start_button.grab_focus()
		GameState.PAUSED:
			resume_button.grab_focus()
		GameState.LEVEL_UP:
			audio_manager.play_sfx("level_up")
			_populate_upgrade_cards()
		GameState.GAME_OVER:
			audio_manager.play_sfx("game_over")
			_update_game_over_summary()
			restart_button.grab_focus()


func _populate_upgrade_cards() -> void:
	for child in upgrade_cards_box.get_children():
		child.queue_free()

	_current_choices = _upgrade_manager.roll_choices(3, weapon_system)
	for i in range(_current_choices.size()):
		var upg: Dictionary = _current_choices[i]
		var cat: String = str(upg.get("category", "passive"))
		var badge: String = "[TOOL]" if cat == "weapon_unlock" else ("[UPG]" if cat == "weapon_upgrade" else "[BUFF]")
		var btn := Button.new()
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.custom_minimum_size = Vector2(310.0, 52.0)
		btn.add_theme_font_size_override("font_size", 12)
		if _hud_bold_font != null:
			btn.add_theme_font_override("font", _hud_bold_font)
		btn.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		var icon_tex: Texture2D = SpriteCache.get_upgrade_icon(upg)
		if icon_tex != null:
			btn.icon = icon_tex
			btn.expand_icon = false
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
	audio_manager.play_sfx("ui_click")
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
	timer_label.text = "Uptime %s" % _format_time(_elapsed_seconds)
	level_label.text = "Lv %d | %d Squashed" % [player.level, _kills]
	weapons_label.text = weapon_system.get_hud_summary()
	meta_label.text = "%s | %d bugs" % [arena_grid.get_biome_name(), enemy_manager.enemies.size()]


func _update_game_over_summary() -> void:
	game_over_stats.text = "Repo: %s\nProd Uptime: %s\nCommit Level: %d\nBugs Squashed: %d\nTech Stack: %s" % [
		arena_grid.get_biome_name(),
		_format_time(_elapsed_seconds),
		player.level,
		_kills,
		weapon_system.get_hud_summary(),
	]


func _format_time(seconds: float) -> String:
	var total: int = int(seconds)
	return "%02d:%02d" % [total / 60, total % 60]


func _trigger_shake(amount: float) -> void:
	if not _screen_shake_enabled:
		return
	_shake_strength = maxf(_shake_strength, amount)


func _get_visible_half_extents() -> Vector2:
	var vp_size: Vector2 = get_viewport().get_visible_rect().size
	var z: Vector2 = camera.zoom
	return Vector2(vp_size.x / maxf(0.1, z.x), vp_size.y / maxf(0.1, z.y)) * 0.5


func _on_viewport_size_changed() -> void:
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


func _on_enemy_killed(enemy_pos: Vector2, xp_value: float, enemy_id: String, _color: Color) -> void:
	_kills += 1
	xp_manager.spawn_orb(enemy_pos, xp_value)
	if enemy_id == "tank":
		audio_manager.play_sfx("tank_boom")
		_trigger_shake(5.5)
	elif enemy_id != "scope_creep_split":
		audio_manager.play_sfx("enemy_death", randf_range(0.92, 1.12))


func _on_enemy_damaged(_enemy_pos: Vector2, _amount: float) -> void:
	audio_manager.play_sfx("enemy_hit", randf_range(0.9, 1.15), -4.0)


func _on_scope_creep_split(_pos: Vector2) -> void:
	audio_manager.play_sfx("scope_split", randf_range(0.95, 1.1))


func _on_buffer_overflow_burst(_pos: Vector2) -> void:
	audio_manager.play_sfx("overflow_burst", randf_range(0.92, 1.08))


func _on_weapon_fired(weapon_id: String) -> void:
	match weapon_id:
		"homing":
			audio_manager.play_sfx("tracer_fire", randf_range(0.95, 1.1), -5.0)
		"codespray":
			audio_manager.play_sfx("codespray_fire", randf_range(0.92, 1.06), -2.0)
		"pulse":
			audio_manager.play_sfx("pulse_fire", randf_range(0.95, 1.05), -2.0)


func _on_shield_hit() -> void:
	audio_manager.play_sfx("shield_hit", randf_range(0.92, 1.15), -3.0)


func _on_xp_collected(amount: float) -> void:
	audio_manager.play_xp_chime()
	player.gain_xp(amount)


func _on_player_health_changed(_current: float, _maximum: float) -> void:
	_update_hud()


func _on_player_xp_changed(current_xp: float, required_xp: float, current_level: int) -> void:
	xp_bar.max_value = maxf(1.0, required_xp)
	xp_bar.value = clampf(current_xp, 0.0, xp_bar.max_value)
	xp_label.text = "XP %d / %d  (Lv %d)" % [int(floor(current_xp)), int(ceil(required_xp)), current_level]


func _on_player_leveled_up(_new_level: int) -> void:
	if _state == GameState.PLAYING:
		_enter_state(GameState.LEVEL_UP)


func _on_player_damaged(_amount: float) -> void:
	audio_manager.play_sfx("player_hit")
	_trigger_shake(7.0)


func _on_player_died() -> void:
	_trigger_shake(9.0)
	_enter_state(GameState.GAME_OVER)


func _on_start_button_pressed() -> void:
	audio_manager.play_sfx("ui_click")
	_start_new_run()


func _on_pause_button_pressed() -> void:
	if _state == GameState.PLAYING:
		audio_manager.play_sfx("ui_click")
		_enter_state(GameState.PAUSED)


func _on_resume_button_pressed() -> void:
	if _state == GameState.PAUSED:
		audio_manager.play_sfx("ui_click")
		_enter_state(GameState.PLAYING)


func _on_restart_button_pressed() -> void:
	audio_manager.play_sfx("ui_click")
	_start_new_run()


func _on_sfx_slider_value_changed(val: float) -> void:
	audio_manager.set_sfx_volume(val)


func _on_music_slider_value_changed(val: float) -> void:
	audio_manager.set_music_volume(val)


func _on_mute_check_toggled(toggled_on: bool) -> void:
	audio_manager.set_muted(toggled_on)


func _on_shake_check_toggled(toggled_on: bool) -> void:
	_screen_shake_enabled = toggled_on
	if not toggled_on:
		_shake_strength = 0.0
		camera.offset = Vector2.ZERO


func _on_dmg_nums_check_toggled(toggled_on: bool) -> void:
	vfx_manager.show_damage_numbers = toggled_on
