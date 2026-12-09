extends Node2D
## Root gameplay controller managing Phase 2 pixel art, 3 biomes, procedural audio, and combat juice.

enum GameState {
	TITLE,
	PLAYING,
	PAUSED,
	LEVEL_UP,
	GAME_OVER,
	VICTORY,
}

const ARENA_HALF_SIZE: Vector2 = Vector2(960.0, 960.0)
const LANDSCAPE_BASE_SIZE: Vector2i = Vector2i(800, 450)
const PORTRAIT_BASE_SIZE: Vector2i = Vector2i(450, 800)
const LANDSCAPE_CAMERA_ZOOM: Vector2 = Vector2(0.84, 0.84)
const PORTRAIT_CAMERA_ZOOM: Vector2 = Vector2(0.86, 0.86)
const SHAKE_DECAY: float = 24.0

var _state: GameState = GameState.TITLE
var _elapsed_seconds: float = 0.0
var _kills: int = 0
var _shake_strength: float = 0.0
var _screen_shake_enabled: bool = true
var _wave_banner_timer: float = 0.0
var _upgrade_manager := UpgradeManager.new()
var _current_choices: Array[Dictionary] = []
var _hud_bold_font: Font = null

@onready var arena_grid: ArenaGrid = $ArenaGrid
@onready var arena_props: ArenaProps = $ArenaProps
@onready var xp_manager: XpManager = $XpManager
@onready var pickup_manager: PickupManager = $PickupManager
@onready var enemy_manager: EnemyManager = $EnemyManager
@onready var boss_manager: BossManager = $BossManager
@onready var weapon_system: WeaponSystem = $WeaponSystem
@onready var player: Player = $Player
@onready var lighting_layer: LightingLayer = $LightingLayer
@onready var camera: Camera2D = $Player/Camera2D
@onready var vfx_manager: VfxManager = $VfxManager
@onready var audio_manager: AudioManager = $AudioManager
@onready var atmosphere_rect: ColorRect = $CanvasLayer/AtmosphereRect
@onready var joystick: TouchJoystick = $CanvasLayer/TouchJoystick

@onready var xp_bar: ProgressBar = $CanvasLayer/XpProgressBar
@onready var xp_label: Label = $CanvasLayer/XpProgressBar/XpLabel
@onready var hp_label: Label = $CanvasLayer/HudMargin/HudVBox/RowTop/HpLabel
@onready var timer_label: Label = $CanvasLayer/HudMargin/HudVBox/RowTop/TimerLabel
@onready var level_label: Label = $CanvasLayer/HudMargin/HudVBox/RowTop/LevelLabel
@onready var weapons_label: Label = $CanvasLayer/HudMargin/HudVBox/RowBottom/WeaponsLabel
@onready var meta_label: Label = $CanvasLayer/HudMargin/HudVBox/RowBottom/MetaLabel
@onready var buff_label: Label = $CanvasLayer/HudMargin/HudVBox/BuffLabel
@onready var boss_bar_margin: MarginContainer = $CanvasLayer/BossBarMargin
@onready var boss_name_label: Label = $CanvasLayer/BossBarMargin/BossVBox/BossNameLabel
@onready var boss_hp_bar: ProgressBar = $CanvasLayer/BossBarMargin/BossVBox/BossHpBar
@onready var wave_banner_label: Label = $CanvasLayer/WaveBannerLabel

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
@onready var crt_check: CheckButton = $CanvasLayer/PauseOverlay/Center/Panel/VBox/CrtCheck
@onready var level_up_overlay: ColorRect = $CanvasLayer/LevelUpOverlay
@onready var upgrade_cards_box: VBoxContainer = $CanvasLayer/LevelUpOverlay/Center/Panel/VBox/UpgradeCardsBox
@onready var game_over_overlay: ColorRect = $CanvasLayer/GameOverOverlay
@onready var game_over_stats: Label = $CanvasLayer/GameOverOverlay/Center/Panel/VBox/StatsLabel
@onready var restart_button: Button = $CanvasLayer/GameOverOverlay/Center/Panel/VBox/RestartButton
@onready var victory_overlay: ColorRect = $CanvasLayer/VictoryOverlay
@onready var victory_stats: Label = $CanvasLayer/VictoryOverlay/Center/Panel/VBox/VictoryStatsLabel
@onready var continue_button: Button = $CanvasLayer/VictoryOverlay/Center/Panel/VBox/ContinueButton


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

	if _wave_banner_timer > 0.0 and _state == GameState.PLAYING and not get_tree().paused:
		_wave_banner_timer = maxf(0.0, _wave_banner_timer - delta)
		if _wave_banner_timer <= 0.0:
			wave_banner_label.visible = false
		else:
			var alpha: float = clampf(_wave_banner_timer / 0.6, 0.0, 1.0)
			wave_banner_label.modulate = Color(1.0, 1.0, 1.0, alpha)


func _physics_process(delta: float) -> void:
	if _state != GameState.PLAYING or get_tree().paused:
		return

	_elapsed_seconds += delta
	player.touch_input = joystick.output_vector
	player.apply_obstacle_pushout(arena_props)

	var visible_half: Vector2 = _get_visible_half_extents()
	arena_props.step_props(delta, player.global_position, ARENA_HALF_SIZE)
	enemy_manager.step_enemies(delta, _elapsed_seconds, player, visible_half, ARENA_HALF_SIZE, arena_props)
	boss_manager.step_bosses(delta, player, enemy_manager, vfx_manager, ARENA_HALF_SIZE)
	weapon_system.step_weapons(delta, player, enemy_manager, vfx_manager, arena_props, boss_manager)
	xp_manager.update_orbs(delta, player.global_position, player.pickup_radius_multiplier)
	pickup_manager.step_pickups(delta, player.global_position, ARENA_HALF_SIZE)
	lighting_layer.step_lighting(delta, player, weapon_system, pickup_manager, boss_manager, enemy_manager, arena_props)
	lighting_layer.update_atmosphere(delta, atmosphere_rect, boss_manager.has_active_boss())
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
	var waves_data: Dictionary = DataLoader.load_json_dict("res://data/waves.json")
	weapon_system.configure(weapons_data)
	enemy_manager.configure(enemies_data)
	enemy_manager.configure_waves(waves_data)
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
	crt_check.button_pressed = true
	lighting_layer.set_crt_enabled(true, atmosphere_rect)
	var title_font: Font = load("res://assets/fonts/font_title.tres") as Font
	RetroUiTheme.apply_to_scene(self, title_font, _hud_bold_font)


func _connect_signals() -> void:
	arena_props.crate_destroyed.connect(_on_crate_destroyed)
	pickup_manager.pickup_collected.connect(_on_pickup_collected)
	enemy_manager.enemy_killed.connect(_on_enemy_killed)
	enemy_manager.enemy_damaged.connect(_on_enemy_damaged)
	enemy_manager.scope_creep_split.connect(_on_scope_creep_split)
	enemy_manager.buffer_overflow_burst.connect(_on_buffer_overflow_burst)
	enemy_manager.wave_changed.connect(_on_wave_changed)
	boss_manager.boss_spawned.connect(_on_boss_spawned)
	boss_manager.boss_hp_changed.connect(_on_boss_hp_changed)
	boss_manager.boss_defeated.connect(_on_boss_defeated)
	boss_manager.boss_slam_impact.connect(_on_boss_slam_impact)
	boss_manager.chest_collected.connect(_on_boss_chest_collected)
	weapon_system.weapon_fired.connect(_on_weapon_fired)
	weapon_system.weapon_evolved.connect(_on_weapon_evolved)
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
	_wave_banner_timer = 0.0
	wave_banner_label.visible = false
	boss_bar_margin.visible = false
	buff_label.visible = false
	camera.offset = Vector2.ZERO
	_current_choices.clear()
	joystick.reset()
	arena_grid.randomize_biome()
	arena_props.generate_for_biome(arena_grid.get_biome_id(), ARENA_HALF_SIZE)
	vfx_manager.clear_all()
	xp_manager.clear_all()
	pickup_manager.reset()
	enemy_manager.reset()
	boss_manager.reset()
	_upgrade_manager.reset()
	player.reset_for_run()
	weapon_system.reset_for_run()
	lighting_layer.reset(player.global_position, atmosphere_rect)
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
	victory_overlay.visible = (next_state == GameState.VICTORY)
	get_tree().paused = (next_state != GameState.PLAYING)
	audio_manager.set_music_ducked(next_state != GameState.PLAYING and next_state != GameState.TITLE)

	if next_state != GameState.PLAYING:
		joystick.reset()
		camera.offset = Vector2.ZERO

	match next_state:
		GameState.TITLE:
			audio_manager.play_title_music()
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
		GameState.VICTORY:
			audio_manager.play_sfx("victory")
			_update_victory_summary()
			continue_button.grab_focus()


func _populate_upgrade_cards() -> void:
	for child in upgrade_cards_box.get_children():
		child.queue_free()

	_current_choices = _upgrade_manager.roll_choices(3, weapon_system, player)
	for i in range(_current_choices.size()):
		var upg: Dictionary = _current_choices[i]
		var cat: String = str(upg.get("category", "passive"))
		var badge: String = "[BUFF]"
		if cat == "weapon_evolution":
			badge = "[EVO!]"
		elif cat == "weapon_unlock":
			badge = "[TOOL]"
		elif cat == "weapon_upgrade":
			badge = "[UPG]"
		var btn := Button.new()
		RetroUiTheme.style_upgrade_button(btn, cat == "weapon_evolution")
		btn.alignment = HORIZONTAL_ALIGNMENT_LEFT
		btn.custom_minimum_size = Vector2(310.0, 52.0)
		btn.add_theme_font_size_override("font_size", 12)
		if cat == "weapon_evolution":
			btn.add_theme_color_override("font_color", Color("#ffe600"))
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
	if player.espresso_timer > 0.0:
		buff_label.visible = true
		buff_label.text = "ESPRESSO +35%% SPD  %.1fs" % player.espresso_timer
	else:
		buff_label.visible = false


func _update_game_over_summary() -> void:
	game_over_stats.text = _build_run_summary_text()


func _update_victory_summary() -> void:
	victory_stats.text = "ILOVEYOU.VBS neutralized! The Web is saved!\n\n" + _build_run_summary_text()


func _build_run_summary_text() -> String:
	return "Repo: %s\nProd Uptime: %s\nCommit Level: %d\nBugs Squashed: %d\nTech Stack: %s" % [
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
	camera.zoom = PORTRAIT_CAMERA_ZOOM if is_portrait else LANDSCAPE_CAMERA_ZOOM


func _on_enemy_killed(enemy_pos: Vector2, xp_value: float, enemy_id: String, _color: Color) -> void:
	_kills += 1
	xp_manager.spawn_orb(enemy_pos, xp_value)
	if enemy_id != "scope_creep_split" and randf() < 0.025:
		pickup_manager.spawn_random_pickup(enemy_pos)
	if enemy_id == "tank":
		audio_manager.play_sfx("tank_boom")
		_trigger_shake(5.5)
	elif enemy_id != "scope_creep_split":
		audio_manager.play_sfx("enemy_death", randf_range(0.92, 1.12))


func _on_crate_destroyed(pos: Vector2) -> void:
	audio_manager.play_sfx("crate_break", randf_range(0.92, 1.08))
	_trigger_shake(2.5)
	if randf() < 0.72:
		pickup_manager.spawn_random_pickup(pos)
	else:
		for _i in range(3):
			xp_manager.spawn_orb(pos + Vector2(randf_range(-12.0, 12.0), randf_range(-12.0, 12.0)), 18.0)


func _on_pickup_collected(pickup_type: String, pos: Vector2) -> void:
	match pickup_type:
		"espresso":
			audio_manager.play_sfx("powerup_pickup")
			player.apply_espresso_buff(18.0)
			vfx_manager.add_callout(pos, "ESPRESSO! +18 HP +35% SPD", Color("#fbbf24"))
		"magnet":
			audio_manager.play_sfx("powerup_pickup", 1.15)
			xp_manager.magnetize_all()
			vfx_manager.add_callout(pos, "GIT PULL! MAGNETIZE XP", Color("#00e5ff"))
		"purge":
			audio_manager.play_sfx("purge_nuke")
			_trigger_shake(8.5)
			lighting_layer.trigger_screen_flash(atmosphere_rect, Color("#ffe8e8"), 0.52)
			vfx_manager.add_tank_shockwave(player.global_position, Color("#ff3b3b"))
			var visible_half: Vector2 = _get_visible_half_extents()
			var purged: int = enemy_manager.damage_all_on_screen(player.global_position, visible_half, 999.0, vfx_manager)
			boss_manager.damage_all_bosses(180.0, vfx_manager)
			vfx_manager.add_callout(pos, "RM -RF! %d PURGED" % purged, Color("#ff4d4d"))


func _on_wave_changed(wave_name: String, burst_event: String) -> void:
	wave_banner_label.text = wave_name
	wave_banner_label.modulate = Color.WHITE
	wave_banner_label.visible = true
	_wave_banner_timer = 3.6
	if burst_event == "miniboss_5m":
		boss_manager.spawn_boss("legacy_monolith", player.global_position, _get_visible_half_extents(), ARENA_HALF_SIZE)
	elif burst_event == "finalboss_10m":
		boss_manager.spawn_boss("prod_deploy", player.global_position, _get_visible_half_extents(), ARENA_HALF_SIZE)
	else:
		audio_manager.play_sfx("wave_alert")


func _on_boss_spawned(boss_id: String, boss_name: String, max_hp: float) -> void:
	boss_name_label.text = boss_name
	boss_hp_bar.max_value = maxf(1.0, max_hp)
	boss_hp_bar.value = max_hp
	boss_bar_margin.visible = true
	audio_manager.play_sfx("boss_siren")
	audio_manager.play_boss_music(boss_id)
	_trigger_shake(7.5)


func _on_boss_hp_changed(boss_name: String, hp: float, max_hp: float) -> void:
	boss_name_label.text = boss_name
	boss_hp_bar.max_value = maxf(1.0, max_hp)
	boss_hp_bar.value = clampf(hp, 0.0, max_hp)


func _on_boss_defeated(boss_id: String, boss_name: String, pos: Vector2) -> void:
	if not boss_manager.has_active_boss():
		boss_bar_margin.visible = false
		audio_manager.resume_biome_music()
	_kills += 1
	_trigger_shake(10.0)
	vfx_manager.add_callout(pos, "%s DEFEATED!" % boss_name, Color("#39ff14"))
	for _i in range(6):
		xp_manager.spawn_orb(pos + Vector2(randf_range(-24.0, 24.0), randf_range(-24.0, 24.0)), 35.0)
	if boss_id == "prod_deploy":
		_enter_state(GameState.VICTORY)
	else:
		audio_manager.play_sfx("tank_boom")


func _on_boss_slam_impact(_pos: Vector2) -> void:
	audio_manager.play_sfx("boss_slam")
	_trigger_shake(6.0)


func _on_boss_chest_collected(pos: Vector2) -> void:
	audio_manager.play_sfx("chest_open")
	player.heal(35.0)
	vfx_manager.add_callout(pos, "BOSS CHEST! +35 HP + UPGRADE!", Color("#ffe600"))
	player.pending_level_ups += 1
	if _state == GameState.PLAYING:
		_enter_state(GameState.LEVEL_UP)


func _on_enemy_damaged(_enemy_pos: Vector2, _amount: float) -> void:
	audio_manager.play_sfx("enemy_hit", randf_range(0.9, 1.15), -4.0)


func _on_scope_creep_split(_pos: Vector2) -> void:
	audio_manager.play_sfx("scope_split", randf_range(0.95, 1.1))


func _on_buffer_overflow_burst(_pos: Vector2) -> void:
	audio_manager.play_sfx("overflow_burst", randf_range(0.92, 1.08))


func _on_weapon_fired(weapon_id: String) -> void:
	var evolved: bool = weapon_system.is_evolved(weapon_id)
	WeaponVfx.play_fire_sfx(audio_manager, weapon_id, evolved)
	if evolved and weapon_id == "pulse":
		_trigger_shake(2.8)


func _on_weapon_evolved(_weapon_id: String, evolved_name: String) -> void:
	lighting_layer.trigger_screen_flash(atmosphere_rect, Color("#fff275"), 0.62)
	wave_banner_label.text = "* EVOLVED: %s *" % evolved_name.to_upper()
	wave_banner_label.modulate = Color.WHITE
	wave_banner_label.visible = true
	_wave_banner_timer = 3.8
	_trigger_shake(9.5)
	WeaponVfx.trigger_evolution_celebration(
		vfx_manager, audio_manager, enemy_manager, player.global_position, evolved_name
	)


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
	lighting_layer.trigger_screen_flash(atmosphere_rect, Color("#ff3b3b"), 0.36)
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


func _on_continue_button_pressed() -> void:
	if _state == GameState.VICTORY:
		audio_manager.play_sfx("ui_click")
		_enter_state(GameState.PLAYING)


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


func _on_crt_check_toggled(toggled_on: bool) -> void:
	lighting_layer.set_crt_enabled(toggled_on, atmosphere_rect)
