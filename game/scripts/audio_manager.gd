class_name AudioManager
extends Node
## Pooled procedural retro SFX player and seamless 3-biome dark-synthwave soundtrack controller.

const SFX_POOL_SIZE: int = 12
const SFX_FILES: Dictionary = {
	"tracer_fire": "res://assets/audio/sfx/sfx_tracer_fire.wav",
	"tracer_evo_fire": "res://assets/audio/sfx/sfx_tracer_evo_fire.wav",
	"codespray_fire": "res://assets/audio/sfx/sfx_codespray_fire.wav",
	"pulse_fire": "res://assets/audio/sfx/sfx_pulse_fire.wav",
	"shield_hit": "res://assets/audio/sfx/sfx_shield_hit.wav",
	"enemy_hit": "res://assets/audio/sfx/sfx_enemy_hit.wav",
	"enemy_death": "res://assets/audio/sfx/sfx_enemy_death.wav",
	"scope_split": "res://assets/audio/sfx/sfx_scope_split.wav",
	"overflow_burst": "res://assets/audio/sfx/sfx_overflow_burst.wav",
	"tank_boom": "res://assets/audio/sfx/sfx_tank_boom.wav",
	"xp_pickup": "res://assets/audio/sfx/sfx_xp_pickup.wav",
	"level_up": "res://assets/audio/sfx/sfx_level_up.wav",
	"player_hit": "res://assets/audio/sfx/sfx_player_hit.wav",
	"game_over": "res://assets/audio/sfx/sfx_game_over.wav",
	"ui_click": "res://assets/audio/sfx/sfx_ui_click.wav",
	"crate_break": "res://assets/audio/sfx/sfx_crate_break.wav",
	"powerup_pickup": "res://assets/audio/sfx/sfx_powerup_pickup.wav",
	"pickup_quick_save": "res://assets/audio/sfx/sfx_pickup_quick_save.wav",
	"pickup_green_tea": "res://assets/audio/sfx/sfx_pickup_green_tea.wav",
	"pickup_espresso": "res://assets/audio/sfx/sfx_pickup_espresso.wav",
	"pickup_magnet": "res://assets/audio/sfx/sfx_pickup_magnet.wav",
	"pickup_construction": "res://assets/audio/sfx/sfx_pickup_construction.wav",
	"pickup_marquee": "res://assets/audio/sfx/sfx_pickup_marquee.wav",
	"purge_nuke": "res://assets/audio/sfx/sfx_purge_nuke.wav",
	"wave_alert": "res://assets/audio/sfx/sfx_wave_alert.wav",
	"boomerang": "res://assets/audio/sfx/sfx_boomerang.wav",
	"firewall": "res://assets/audio/sfx/sfx_firewall.wav",
	"drone_zap": "res://assets/audio/sfx/sfx_drone_zap.wav",
	"weapon_evolve": "res://assets/audio/sfx/sfx_weapon_evolve.wav",
	"boss_siren": "res://assets/audio/sfx/sfx_boss_siren.wav",
	"boss_slam": "res://assets/audio/sfx/sfx_boss_slam.wav",
	"chest_open": "res://assets/audio/sfx/sfx_chest_open.wav",
	"victory": "res://assets/audio/sfx/sfx_victory.wav",
}
const SFX_MIN_INTERVALS: Dictionary = {
	"tracer_fire": 0.08,
	"tracer_evo_fire": 0.09,
	"drone_zap": 0.14,
	"firewall": 0.12,
	"enemy_hit": 0.05,
	"enemy_death": 0.05,
	"shield_hit": 0.07,
	"xp_pickup": 0.045,
}
const BIOME_MUSIC_CANDIDATES: Dictionary = {
	"blueprint": [
		"res://assets/audio/music/bgm_blueprint.ogg",
		"res://assets/audio/music/bgm_blueprint.wav",
	],
	"code": [
		"res://assets/audio/music/bgm_code.ogg",
		"res://assets/audio/music/bgm_code.wav",
	],
	"circuit": [
		"res://assets/audio/music/bgm_circuit.ogg",
		"res://assets/audio/music/bgm_circuit.wav",
	],
	"boss_1": [
		"res://assets/audio/music/bgm_boss_1.ogg",
		"res://assets/audio/music/bgm_boss_1.wav",
	],
	"boss_2": [
		"res://assets/audio/music/bgm_boss_2.ogg",
		"res://assets/audio/music/bgm_boss_2.wav",
	],
	"boss": [
		"res://assets/audio/music/bgm_boss.ogg",
		"res://assets/audio/music/bgm_boss.wav",
	],
	"title": [
		"res://assets/audio/music/bgm_title.ogg",
		"res://assets/audio/music/bgm_title.wav",
	],
}

var sfx_volume: float = 0.8
var music_volume: float = 0.55
var muted: bool = false

var _streams: Dictionary = {}
var _music_streams: Dictionary = {}
var _current_biome_id: String = ""
var _active_music_id: String = ""
var _sfx_players: Array[AudioStreamPlayer] = []
var _next_player_idx: int = 0
var _last_play_times: Dictionary = {}
var _music_player: AudioStreamPlayer = null
var _music_ducked: bool = false
var _xp_combo_steps: int = 0
var _xp_combo_reset_timer: float = 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_preload_streams()
	_setup_players()
	_apply_volumes()


func _process(delta: float) -> void:
	if _xp_combo_reset_timer > 0.0:
		_xp_combo_reset_timer -= delta
		if _xp_combo_reset_timer <= 0.0:
			_xp_combo_steps = 0


func play_sfx(sfx_id: String, pitch_scale: float = 1.0, volume_offset_db: float = 0.0) -> void:
	if muted or sfx_volume <= 0.001:
		return
	if not _streams.has(sfx_id):
		return

	var now_sec: float = float(Time.get_ticks_msec()) * 0.001
	var min_gap: float = float(SFX_MIN_INTERVALS.get(sfx_id, 0.02))
	if _last_play_times.has(sfx_id) and (now_sec - float(_last_play_times[sfx_id])) < min_gap:
		return
	_last_play_times[sfx_id] = now_sec

	var player_node: AudioStreamPlayer = _sfx_players[_next_player_idx]
	_next_player_idx = (_next_player_idx + 1) % _sfx_players.size()
	player_node.stream = _streams[sfx_id] as AudioStream
	player_node.pitch_scale = pitch_scale
	player_node.volume_db = linear_to_db(sfx_volume) + volume_offset_db
	player_node.play()


func play_xp_chime() -> void:
	var pitch: float = minf(1.48, 1.0 + float(_xp_combo_steps) * 0.045)
	_xp_combo_steps = mini(_xp_combo_steps + 1, 12)
	_xp_combo_reset_timer = 0.48
	play_sfx("xp_pickup", pitch, -3.0)


func play_biome_music(biome_id: String) -> void:
	if _music_player == null:
		return
	var target_id: String = biome_id if _music_streams.has(biome_id) else "code"
	if not _music_streams.has(target_id):
		return
	_current_biome_id = target_id
	_play_track(target_id)


func play_title_music() -> void:
	if _music_player == null:
		return
	if _music_streams.has("title"):
		_play_track("title")


func play_boss_music(boss_id: String = "") -> void:
	if _music_player == null:
		return
	if boss_id == "legacy_monolith" and _music_streams.has("boss_1"):
		_play_track("boss_1")
	elif boss_id == "prod_deploy" and _music_streams.has("boss_2"):
		_play_track("boss_2")
	elif _music_streams.has("boss"):
		_play_track("boss")
	elif _music_streams.has("boss_1"):
		_play_track("boss_1")


func resume_biome_music() -> void:
	if not _current_biome_id.is_empty():
		play_biome_music(_current_biome_id)


func _play_track(track_id: String) -> void:
	if _active_music_id != track_id or not _music_player.playing:
		_active_music_id = track_id
		_music_player.stop()
		_music_player.stream = _music_streams[track_id] as AudioStream
		_music_player.play()
	_apply_volumes()


func set_music_ducked(ducked: bool) -> void:
	_music_ducked = ducked
	_apply_volumes()


func set_sfx_volume(value: float) -> void:
	sfx_volume = clampf(value, 0.0, 1.0)
	_apply_volumes()


func set_music_volume(value: float) -> void:
	music_volume = clampf(value, 0.0, 1.0)
	_apply_volumes()


func set_muted(is_muted: bool) -> void:
	muted = is_muted
	_apply_volumes()


func _preload_streams() -> void:
	for sfx_id in SFX_FILES.keys():
		var path: String = str(SFX_FILES[sfx_id])
		if ResourceLoader.exists(path):
			_streams[sfx_id] = load(path)

	for track_id in BIOME_MUSIC_CANDIDATES.keys():
		var candidates: Array = BIOME_MUSIC_CANDIDATES[track_id] as Array
		for m_path_var in candidates:
			var m_path: String = str(m_path_var)
			if ResourceLoader.exists(m_path):
				_music_streams[track_id] = load(m_path) as AudioStream
				break


func _setup_players() -> void:
	for _i in range(SFX_POOL_SIZE):
		var sp := AudioStreamPlayer.new()
		add_child(sp)
		_sfx_players.append(sp)

	_music_player = AudioStreamPlayer.new()
	add_child(_music_player)


func _apply_volumes() -> void:
	if _music_player == null:
		return
	if muted or music_volume <= 0.001:
		_music_player.volume_db = -80.0
	else:
		var duck_db: float = -8.5 if _music_ducked else 0.0
		_music_player.volume_db = linear_to_db(music_volume) - 5.0 + duck_db
