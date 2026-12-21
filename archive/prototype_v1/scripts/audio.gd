extends Node
## Musik mit nahtlosem Variantenwechsel (wie bei den N64-Klassikern), Soundeffekte, Brabbel-Stimmen.

var _streams := {}
var _music_a: AudioStreamPlayer
var _music_b: AudioStreamPlayer
var _cur_base := ""
var _cur_var := ""
var _var_target := 0.0
var _var_mix := 0.0
var _duck := 1.0
var _duck_t := 0.0
var _pool: Array[AudioStreamPlayer] = []
var _pool_i := 0
var _fade := 1.0
var _fade_target := 1.0


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_music_a = AudioStreamPlayer.new()
	_music_b = AudioStreamPlayer.new()
	add_child(_music_a)
	add_child(_music_b)
	for i in 16:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_pool.append(p)


func get_stream(n: String) -> AudioStream:
	if _streams.has(n):
		return _streams[n]
	var path := "res://assets/audio/%s.ogg" % n
	if not ResourceLoader.exists(path):
		_streams[n] = null
		return null
	var s: AudioStream = load(path)
	_streams[n] = s
	return s


func music(base: String, variant := "") -> void:
	if base == _cur_base and variant == _cur_var:
		return
	_cur_base = base
	_cur_var = variant
	var sa := get_stream(base)
	if sa is AudioStreamOggVorbis:
		sa.loop = true
	_music_a.stream = sa
	_music_a.play()
	if variant != "":
		var sb := get_stream(variant)
		if sb is AudioStreamOggVorbis:
			sb.loop = true
		_music_b.stream = sb
		_music_b.play()
	else:
		_music_b.stop()
	_var_mix = 0.0
	_var_target = 0.0
	_fade = 0.0
	_fade_target = 1.0


func stop_music() -> void:
	_fade_target = 0.0


func set_variant(on: bool) -> void:
	_var_target = 1.0 if on else 0.0


func duck(seconds: float) -> void:
	# Musik kurz absenken (z. B. während eines Jingles)
	_duck_t = seconds


func _process(delta: float) -> void:
	_var_mix = move_toward(_var_mix, _var_target, delta * 1.5)
	_fade = move_toward(_fade, _fade_target, delta * 1.2)
	if _duck_t > 0.0:
		_duck_t -= delta
		_duck = move_toward(_duck, 0.08, delta * 6.0)
	else:
		_duck = move_toward(_duck, 1.0, delta * 1.2)
	var v: float = Game.music_vol * _fade * _duck
	_music_a.volume_db = linear_to_db(maxf(0.0001, v * (1.0 - _var_mix)))
	_music_b.volume_db = linear_to_db(maxf(0.0001, v * _var_mix))
	# Varianten synchron halten
	if _music_b.playing and _music_a.playing and absf(_music_a.get_playback_position() - _music_b.get_playback_position()) > 0.15:
		_music_b.seek(_music_a.get_playback_position())


func sfx(n: String, pitch := 1.0, vol_db := 0.0) -> void:
	var s := get_stream(n)
	if s == null:
		return
	var p := _pool[_pool_i]
	_pool_i = (_pool_i + 1) % _pool.size()
	p.stream = s
	p.pitch_scale = pitch
	p.volume_db = vol_db + linear_to_db(maxf(0.0001, Game.sfx_vol))
	p.play()


func sfx_at(n: String, pos: Vector3, pitch := 1.0, vol_db := 0.0) -> void:
	var cam := get_viewport().get_camera_3d()
	if cam:
		var d := cam.global_position.distance_to(pos)
		if d > 40.0:
			return
		vol_db -= d * 0.35
	sfx(n, pitch, vol_db)


func jingle(n: String) -> void:
	var s := get_stream(n)
	if s:
		duck(s.get_length() + 0.2)
	sfx(n, 1.0, 2.0)


func voice(who: String) -> void:
	var i := randi() % 6
	var p := 0.92 + randf() * 0.18
	sfx("voice_%s_%d" % [who, i], p, -3.0)
