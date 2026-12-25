extends Node
## Läuft den Weg der Grafikprobe wirklich ab: steuert die Figur über die Eingabe von Punkt zu Punkt und meldet, wo sie hängen
## bleibt. Die Figur wird zuerst auf den ersten Punkt gesetzt. Punkte als "x,höhe,z" in Spielkoordinaten:
## godot --headless --path . res://tools/tests/grafik_lauf.tscn -- 0,1,12 1,2,5 ...

const SCENE: String = "res://scenes/levels/grafikprobe.tscn"
const REACH: float = 0.9          ## so nah muss die Figur an einen Punkt heran
const PATIENCE: float = 3.0       ## Sekunden ohne Fortschritt, bis die Stelle als Hänger gilt

var _player: Player
var _points: PackedVector3Array = []
var _next: int = 0
var _best: float = INF
var _stuck: float = 0.0
var _time: float = 0.0
var _fails: int = 0
var _picked: int = 0


func _ready() -> void:
	for a: String in OS.get_cmdline_user_args():
		var p: PackedFloat64Array = a.split_floats(",")
		_points.append(Vector3(p[0], p[1], p[2]))
	EventBus.collectible_picked.connect(func(_kind: StringName, _at: Vector3) -> void: _picked += 1)
	_start.call_deferred()


func _start() -> void:
	var level: Node3D = (load(SCENE) as PackedScene).instantiate() as Node3D
	add_child(level)
	await get_tree().create_timer(1.0).timeout
	_player = level.get_node(^"Player") as Player
	if not _points.is_empty():      # am ersten Punkt beginnen: so lassen sich auch Wege abseits des Startplatzes prüfen
		_player.global_position = _points[0] + Vector3(0.0, 0.6, 0.0)
		_player.velocity = Vector3.ZERO


func _physics_process(delta: float) -> void:
	if _player == null or _next >= _points.size():
		return
	_time += delta
	var here: Vector3 = _player.global_position
	var to: Vector2 = Vector2(_points[_next].x - here.x, _points[_next].z - here.z)
	if to.length() < REACH and absf(here.y - _points[_next].y) < 1.5:
		_advance()
		return
	if to.length() < _best - 0.05:
		_best = to.length()
		_stuck = 0.0
	else:
		_stuck += delta
	if _stuck > PATIENCE:
		_fails += 1
		print("HÄNGT vor Punkt %d (%.1f, %.1f, %.1f): Figur bei %.1f, %.1f, %.1f, Zustand %s" % [_next, _points[_next].x, _points[_next].y, _points[_next].z, here.x, here.y, here.z,
				_player.state_machine.current.name])
		_player.global_position = _points[_next] + Vector3(0.0, 1.0, 0.0)
		_player.velocity = Vector3.ZERO
		_advance()
		return
	_steer(to.normalized())


func _advance() -> void:
	_next += 1
	_best = INF
	_stuck = 0.0
	if _next >= _points.size():
		for a: StringName in [&"move_forward", &"move_back", &"move_left", &"move_right"]:
			Input.action_release(a)
		print("LAUF fertig: %d Punkte in %.1f s, Hänger: %d, Ende bei Höhe %.2f, eingesammelt: %d" % [_points.size(), _time, _fails, _player.global_position.y, _picked])
		get_tree().quit()


func _steer(dir: Vector2) -> void:
	var cam: Camera3D = get_viewport().get_camera_3d()
	var f: Vector3 = -cam.global_basis.z
	var r: Vector3 = cam.global_basis.x
	var x: float = dir.dot(Vector2(r.x, r.z).normalized())
	var y: float = dir.dot(Vector2(f.x, f.z).normalized())
	_press(&"move_right", x)
	_press(&"move_left", -x)
	_press(&"move_forward", y)
	_press(&"move_back", -y)


func _press(action: StringName, strength: float) -> void:
	if strength > 0.05:
		Input.action_press(action, minf(strength, 1.0))
	else:
		Input.action_release(action)
