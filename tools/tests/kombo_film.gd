extends Node
## Zeigt die Schlagfolge und Odettes Auftritte von vorn: vier Hiebe am Boden, dann Sprung mit Picken, dann Sprung mit Flattern.
## Für einen Film: godot --write-movie kombo.avi --fixed-fps 30 --path . res://tools/tests/kombo_film.tscn

const SCENE: String = "res://scenes/levels/grafikprobe.tscn"
## Zeitplan: Sekunde -> Aktion ("attack", "jump", "+jump" = halten, "-jump" = loslassen).
const PLAN: Array = [[1.2, "attack"], [1.6, "attack"], [2.0, "attack"], [2.4, "attack"], [4.4, "jump"], [4.65, "attack"], [5.8, "+jump"], [6.15, "-jump"], [6.2, "+jump"],
		[7.5, "-jump"], [8.2, "jump"], [8.5, "+crouch"], [9.2, "-crouch"]]

var _t: float = 0.0
var _next: int = 0
var _release: Array[StringName] = []
var _player: Player
var _cam: Camera3D
var _last: String = ""


func _ready() -> void:
	var level: Node3D = (load(SCENE) as PackedScene).instantiate() as Node3D
	add_child(level)
	_player = level.get_node(^"Player") as Player
	_cam = Camera3D.new()
	_cam.fov = 34.0
	add_child(_cam)


func _physics_process(delta: float) -> void:
	_t += delta
	for a: StringName in _release:
		Input.action_release(a)
	_release.clear()
	var front: Vector3 = _player.motor.forward()
	var side: Vector3 = front.cross(Vector3.UP).normalized()
	var ahead: float = 3.4 if _t < 3.9 else -3.6      # Schlagfolge von vorn, Odettes Auftritte von hinten (wie die Spielkamera)
	_cam.global_position = _player.global_position + front * ahead + side * 3.0 + Vector3.UP * 1.7
	_cam.look_at(_player.global_position + Vector3.UP * 1.1)
	var now: String = "%s / %s" % [_player.state_machine.current.name, _player.anim.current()]
	if now != _last:
		print("%.2f  %s" % [_t, now])
		_last = now
	_cam.make_current()
	while _next < PLAN.size() and _t >= float(PLAN[_next][0]):
		var what: String = PLAN[_next][1]
		if what.begins_with("+"):
			Input.action_press(StringName(what.substr(1)))
		elif what.begins_with("-"):
			Input.action_release(StringName(what.substr(1)))
		else:
			Input.action_press(StringName(what))
			_release.append(StringName(what))
		print("%.2f %s -> %s / %s" % [_t, what, _player.state_machine.current.name, _player.anim.current()])
		_next += 1
	if _t > 9.8:
		get_tree().quit()
