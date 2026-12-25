extends Node
## Zeigt Stampfer, Ducken und Wasser aus der Nähe: Sprung mit Bohrer-Stampfer am Strand, Ducken, Schleichen und Salto, Sturz in die
## flache Lagune und Waten, Sturz ins tiefe Meer und Schwimmen. Meldet am Ende die höchste Zahl der Zeichenaufrufe je Abschnitt.
## Für einen Film: godot --write-movie wucht.avi --fixed-fps 30 --path . res://tools/tests/wucht_film.tscn
## Mit "-- kurz" nur Stampfer und Sturz in die Lagune (4,6 s) – für den langsamen PC-Renderer ohne Grafikkarte.

const SCENE: String = "res://scenes/levels/grafikprobe.tscn"
## Zeitplan: Sekunde -> Aktion ("jump" = antippen, "+x" = halten, "-x" = loslassen, "@x,y,z" = Figur dorthin setzen,
## "cam:x,y,z" = Kamera-Abstand zur Figur, "fix" / "frei" = Kamera bleibt stehen / folgt der Figur wieder).
const PLAN: Array = [[0.1, "fix"], [0.8, "jump"], [1.05, "+crouch"], [1.7, "-crouch"], [2.3, "frei"], [2.3, "+crouch"], [3.1, "+move_forward"], [3.9, "jump"], [3.95, "-crouch"],
		[4.0, "-move_forward"], [5.4, "cam:-3.4,2.6,5.4"], [5.4, "@-8,3.5,4"], [6.1, "+move_forward"], [7.6, "-move_forward"], [7.8, "@-25,6.5,12"], [9.0, "+move_forward"],
		[11.4, "-move_forward"]]

const SHORT: Array = [[0.1, "fix"], [0.5, "jump"], [0.75, "+crouch"], [1.3, "-crouch"], [2.2, "frei"], [2.2, "cam:-3.4,2.6,5.4"], [2.2, "@-8,3.5,4"], [2.9, "+move_forward"],
		[4.2, "-move_forward"]]

var _plan: Array = PLAN
var _end: float = 12.0
var _t: float = 0.0
var _next: int = 0
var _release: Array[StringName] = []
var _player: Player
var _cam: Camera3D
var _offset: Vector3 = Vector3(3.2, 2.2, 5.0)
var _fixed: bool = false
var _calls: Dictionary = {}
var _anchor: Vector3


func _ready() -> void:
	var level: Node3D = (load(SCENE) as PackedScene).instantiate() as Node3D
	add_child(level)
	_player = level.get_node(^"Player") as Player
	if "kurz" in OS.get_cmdline_user_args():
		_plan = SHORT
		_end = 4.6
	_cam = Camera3D.new()
	_cam.fov = 44.0
	add_child(_cam)
	EventBus.player_pounded.connect(func(w: Vector3, n: Vector3) -> void: print("%.2f Einschlag bei Höhe %.2f, Bodenneigung %.0f°" % [_t, w.y, rad_to_deg(n.angle_to(Vector3.UP))]))


## Merkt je Abschnitt die höchste Zahl der Zeichenaufrufe (Stampfer, flaches Wasser, Meer) und meldet sie am Ende.
func _process(_delta: float) -> void:
	var part: String = "Stampfer" if _t < 2.3 else ("Ducken" if _t < 5.4 else ("Lagune" if _t < 7.8 else "Meer"))
	var now: int = int(RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME))
	_calls[part] = maxi(int(_calls.get(part, 0)), now)


func _physics_process(delta: float) -> void:
	_t += delta
	for a: StringName in _release:
		Input.action_release(a)
	_release.clear()
	if not _fixed:
		_anchor = _player.global_position
	_cam.global_position = _anchor + _offset
	_cam.look_at(_anchor + Vector3.UP * 0.9)
	_cam.make_current()
	while _next < _plan.size() and _t >= float(_plan[_next][0]):
		var what: String = _plan[_next][1]
		if what == "fix" or what == "frei":
			_fixed = what == "fix"
		elif what.begins_with("cam:"):
			var o: PackedStringArray = what.substr(4).split(",")
			_offset = Vector3(float(o[0]), float(o[1]), float(o[2]))
		elif what.begins_with("@"):
			var v: PackedStringArray = what.substr(1).split(",")
			_player.global_position = Vector3(float(v[0]), float(v[1]), float(v[2]))
			_player.velocity = Vector3.ZERO
		elif what.begins_with("+"):
			Input.action_press(StringName(what.substr(1)))
		elif what.begins_with("-"):
			Input.action_release(StringName(what.substr(1)))
		else:
			Input.action_press(StringName(what))
			_release.append(StringName(what))
		print("%.2f %s -> %s, Höhe %.2f" % [_t, what, _player.state_machine.current.name, _player.global_position.y])
		_next += 1
	if _t > _end:
		print("Zeichenaufrufe höchstens: ", _calls)
		get_tree().quit()
