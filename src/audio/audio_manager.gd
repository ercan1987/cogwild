extends Node
## Klang (Autoload "Audio"): hört nur auf den EventBus. Musik mit A/B-Überblendung, Jingles ducken die
## Musik, Geräusche aus einem kleinen Pool, Stimmen-Brabbeln je Sprecher bei jeder Dialogzeile.

var config: AudioConfig = preload("res://resources/audio_config.tres")
var _music: Array[AudioStreamPlayer] = []
var _deck: int = 0
var _music_name: String = ""
var _jingle: AudioStreamPlayer
var _voice: AudioStreamPlayer
var _pool: Array[AudioStreamPlayer] = []
var _next: int = 0
var _cache: Dictionary = {}
var _quiet_until: float = 0.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	for i in 2:
		_music.append(_player(-80.0))
	_jingle = _player(config.jingle_db)
	_jingle.finished.connect(func() -> void: _duck(false))
	_voice = _player(config.voice_db)
	for i in 6:
		_pool.append(_player(config.sfx_db))
	EventBus.player_state_changed.connect(_on_state)
	EventBus.player_landed.connect(func(h: float) -> void: if h > 1.2: sfx("land"))
	EventBus.player_pounded.connect(func(_w: Vector3, _n: Vector3) -> void: sfx("pound_land"))
	EventBus.collectible_picked.connect(func(k: StringName, _w: Vector3) -> void: sfx(str(config.pickup_sfx.get(k, ""))))
	EventBus.gear_celebration_started.connect(func(_g: Node3D) -> void: jingle("jingle_gear"))
	EventBus.ability_unlocked.connect(func(_a: StringName) -> void: jingle("jingle_learn"))
	EventBus.dialogue_started.connect(func(_s: Node) -> void: sfx("text_open"))
	EventBus.dialogue_line_shown.connect(_babble)
	EventBus.world_time_changed.connect(func(_p: int) -> void: sfx("tick"))
	EventBus.showcase_started.connect(func(_t: Node3D) -> void: jingle("jingle_door"))
	EventBus.sfx_requested.connect(sfx)
	EventBus.player_defeated.connect(func() -> void: jingle("jingle_gameover"))


func _player(db: float) -> AudioStreamPlayer:
	var p: AudioStreamPlayer = AudioStreamPlayer.new()
	p.volume_db = db
	add_child(p)
	return p


func _stream(path: String) -> AudioStream:
	if not _cache.has(path):
		_cache[path] = load(path) if ResourceLoader.exists(path) else null
	return _cache[path] as AudioStream


## Neue Welt: kurz still (Startereignisse wie die Uhr-Stellung klingen nicht), dann Musik.
func start_world(music_name: String) -> void:
	_quiet_until = Time.get_ticks_msec() / 1000.0 + 0.6
	music(music_name)


func music(n: String) -> void:
	if n == _music_name or n == "":
		return
	_music_name = n
	var old: AudioStreamPlayer = _music[_deck]
	_deck = 1 - _deck
	var neu: AudioStreamPlayer = _music[_deck]
	neu.stream = _stream("res://assets/audio/music/%s.ogg" % n)
	if neu.stream == null:
		return
	neu.volume_db = -80.0
	neu.play()
	var t: Tween = create_tween().set_parallel()
	t.tween_property(neu, "volume_db", config.music_db, config.crossfade_time)
	t.tween_property(old, "volume_db", -80.0, config.crossfade_time)
	t.chain().tween_callback(old.stop)


func sfx(n: String) -> void:
	if n == "" or Time.get_ticks_msec() / 1000.0 < _quiet_until or GameState.restoring:
		return
	var s: AudioStream = _stream("res://assets/audio/sfx/%s.ogg" % n)
	if s == null:
		return
	var p: AudioStreamPlayer = _pool[_next]
	_next = (_next + 1) % _pool.size()
	p.stream = s
	p.pitch_scale = randf_range(0.95, 1.05)
	p.play()


func jingle(n: String) -> void:
	if GameState.restoring:
		return
	_jingle.stream = _stream("res://assets/audio/music/%s.ogg" % n)
	if _jingle.stream:
		_duck(true)
		_jingle.play()


func _duck(on: bool) -> void:
	var p: AudioStreamPlayer = _music[_deck]
	create_tween().tween_property(p, "volume_db", config.music_db + (config.duck_db if on else 0.0), 0.3)


func _on_state(state: StringName) -> void:
	if state == &"Air":
		var pl: Player = get_tree().get_first_node_in_group(&"player") as Player
		if pl and pl.velocity.y > 4.0:
			sfx("jump")
		return
	sfx(str(config.state_sfx.get(state, "")))


func _babble(speaker: String) -> void:
	var prefix: String = str(config.voices.get(speaker, ""))
	if prefix == "":
		return
	_voice.stream = _stream("res://assets/audio/voices/%s_%d.ogg" % [prefix, randi() % config.voices_per_speaker])
	_voice.pitch_scale = randf_range(0.97, 1.05)
	_voice.play()
