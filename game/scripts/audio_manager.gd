class_name AudioManager
extends Node
## Pooled procedural retro SFX player and looping dark-synthwave soundtrack controller.

const SFX_POOL_SIZE: int = 12
const SFX_FILES: Dictionary = {
	"tracer_fire": "res://assets/audio/sfx/sfx_tracer_fire.wav",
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
}
const SFX_MIN_INTERVALS: Dictionary = {
	"tracer_fire": 0.08,
	"enemy_hit": 0.05,
	"enemy_death": 0.05,
	"shield_hit": 0.07,
	"xp_pickup": 0.045,
}
const MUSIC_PATH: String = "res://assets/audio/music/bgm_deadline.wav"

var sfx_volume: float = 0.8
var music_volume: float = 0.55
var muted: bool = false

var _streams: Dictionary = {}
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


func start_music() -> void:
	if _music_player == null or _music_player.stream == null:
		return
	if not _music_player.playing:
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


func _setup_players() -> void:
	for _i in range(SFX_POOL_SIZE):
		var sp := AudioStreamPlayer.new()
		add_child(sp)
		_sfx_players.append(sp)

	_music_player = AudioStreamPlayer.new()
	add_child(_music_player)
	if ResourceLoader.exists(MUSIC_PATH):
		var bgm: AudioStream = load(MUSIC_PATH) as AudioStream
		if bgm is AudioStreamWAV:
			var wav: AudioStreamWAV = (bgm as AudioStreamWAV).duplicate() as AudioStreamWAV
			wav.loop_mode = AudioStreamWAV.LOOP_FORWARD
			wav.loop_begin = 0
			wav.loop_end = wav.data.size() / 2
			_music_player.stream = wav
		else:
			_music_player.stream = bgm


func _apply_volumes() -> void:
	if _music_player == null:
		return
	if muted or music_volume <= 0.001:
		_music_player.volume_db = -80.0
	else:
		var duck_db: float = -8.5 if _music_ducked else 0.0
		_music_player.volume_db = linear_to_db(music_volume) - 5.0 + duck_db
