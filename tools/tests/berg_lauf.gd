extends Node
## Läuft den Hauptweg des Bergs (Klapperklippen 3.0) wirklich ab, vom Ankunftssteg bis zum Gipfel: steuert die Figur über die
## Eingabe von Punkt zu Punkt und meldet, wo sie hängen bleibt oder vom Weg fällt. Der Weg steht in tools/tests/berg_weg.txt
## (schreibt tools/levelgen/berg/gen_berg.py). Aufruf, wahlweise nur ein Stück des Wegs und mit Sprung an einen Aufzug:
## godot --headless --fixed-fps 60 --path . res://tools/tests/berg_lauf.tscn -- [erster Punkt] [letzter Punkt] [verlauf]

const SCENE: String = "res://scenes/levels/berg.tscn"
const ROUTE: String = "res://tools/tests/berg_weg.txt"
const REACH: float = 1.6          ## so nah muss die Figur an einen Punkt heran
const PATIENCE: float = 4.0       ## Sekunden ohne Fortschritt, bis die Stelle als Hänger gilt

var _player: Player
var _points: PackedVector3Array = []
var _next: int = 0
var _last: int = 0
var _best: float = INF
var _stuck: float = 0.0
var _time: float = 0.0
var _fails: int = 0
var _picked: int = 0
var _low: float = 0.0             ## größter Abstand unter dem Weg (Absturz)


func _ready() -> void:
	for line: String in FileAccess.get_file_as_string(ROUTE).split("\n", false):
		var p: PackedFloat64Array = line.split_floats(",")
		_points.append(Vector3(p[0], p[1], p[2]))
	var args: PackedStringArray = OS.get_cmdline_user_args()
	_next = int(args[0]) if args.size() > 0 else 0
	_last = mini(int(args[1]), _points.size() - 1) if args.size() > 1 else _points.size() - 1
	EventBus.collectible_picked.connect(func(_kind: StringName, _at: Vector3) -> void: _picked += 1)
	_start.call_deferred()


func _start() -> void:
	var level: Node3D = (load(SCENE) as PackedScene).instantiate() as Node3D
	add_child(level)
	await get_tree().create_timer(1.0).timeout
	_player = level.get_node(^"Player") as Player
	if _next > 0:
		_player.global_position = _points[_next] + Vector3(0.0, 0.8, 0.0)
		_player.velocity = Vector3.ZERO
	print("LAUF beginnt bei Punkt %d (%.1f, %.1f, %.1f), Figur bei %.1f, %.1f, %.1f" % [_next, _points[_next].x, _points[_next].y, _points[_next].z,
			_player.global_position.x, _player.global_position.y, _player.global_position.z])


func _physics_process(delta: float) -> void:
	if _player == null or _next > _last:
		return
	_time += delta
	var here: Vector3 = _player.global_position
	var goal: Vector3 = _points[_next]
	var to: Vector2 = Vector2(goal.x - here.x, goal.z - here.z)
	_low = minf(_low, here.y - goal.y)
	if OS.get_cmdline_user_args().size() > 2 and Engine.get_physics_frames() % 20 == 0:      # drittes Argument: Verlauf mitschreiben
		print("  %.1f s: Figur %.2f, %.2f, %.2f  Tempo %.1f  Boden %s  Wand %s  Zustand %s  Ziel %d" % [_time, here.x, here.y, here.z, _player.velocity.length(),
				_player.is_on_floor(), _player.is_on_wall(), _player.state_machine.current.name, _next])
	if to.length() < REACH and absf(here.y - goal.y) < 2.2:
		_advance()
		return
	if to.length() < _best - 0.05:
		_best = to.length()
		_stuck = 0.0
	else:
		_stuck += delta
	if _stuck > PATIENCE or here.y < goal.y - 6.0:
		_fails += 1
		print("HÄNGT vor Punkt %d (%.1f, %.1f, %.1f): Figur bei %.1f, %.1f, %.1f, Zustand %s" % [_next, goal.x, goal.y, goal.z, here.x, here.y, here.z,
				_player.state_machine.current.name])
		_player.global_position = goal + Vector3(0.0, 1.0, 0.0)
		_player.velocity = Vector3.ZERO
		_advance()
		return
	_steer(to.normalized())


func _advance() -> void:
	_next += 1
	_best = INF
	_stuck = 0.0
	if _next > _last:
		for a: StringName in [&"move_forward", &"move_back", &"move_left", &"move_right"]:
			Input.action_release(a)
		print("LAUF fertig: bis Punkt %d in %.1f s, Hänger: %d, Ende bei Höhe %.2f, eingesammelt: %d, tiefster Stand unter dem Weg %.2f m" % [_last, _time, _fails,
				_player.global_position.y, _picked, _low])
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
