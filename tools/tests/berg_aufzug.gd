extends Node
## Prüft die Aufzüge des Bergs (Klapperklippen 3.0): Die Figur steigt unten auf jede Plattform, fährt mit nach oben und über die
## Schulter und geht dort mit der echten Steuerung zum Berg hin von der Plattform.
## godot --headless --fixed-fps 60 --path . res://tools/tests/berg_aufzug.tscn

const SCENE: String = "res://scenes/levels/berg.tscn"
const AXIS: Vector2 = Vector2(0.0, -12.0)      ## Mitte des Bergs (x, z): dorthin steigt man oben aus

var _player: Player
var _failed: int = 0


func _ready() -> void:
	var level: Node3D = (load(SCENE) as PackedScene).instantiate() as Node3D
	add_child(level)
	var lifts: Array[Node] = level.get_node(^"Aufzuege").get_children()
	var base: Dictionary[Node, Vector3] = {}
	for lift: Node in lifts:
		base[lift] = (lift as Node3D).position
	await get_tree().create_timer(1.0).timeout
	_player = level.get_node(^"Player") as Player
	for lift: Node in lifts:
		var body: MovingPlatform = lift as MovingPlatform
		var top: Vector3 = base[lift] + body.points[body.points.size() - 1]      # oberer Halt: erst hinauf, dann über die Schulter
		while body.position.distance_to(base[lift]) > 0.02:
			await get_tree().physics_frame
		_player.global_position = body.global_position + Vector3(0.0, 0.3, 0.0)
		_player.velocity = Vector3.ZERO
		var lowest: float = 0.0
		while body.position.distance_to(top) > 0.02:
			await get_tree().physics_frame
			lowest = minf(lowest, _player.global_position.y - body.global_position.y)
			if not OS.get_cmdline_user_args().is_empty() and Engine.get_physics_frames() % 30 == 0:      # Argument "verlauf": Fahrt mitschreiben
				var under: String = String((_player.get_last_slide_collision().get_collider() as Node).name) if _player.get_slide_collision_count() > 0 else "-"
				print("  %s bei %s, Figur %s (Boden %s, steht auf %s, Tempo %s, Zustand %s)" % [lift.name, body.position, _player.global_position - body.global_position, _player.is_on_floor(), under,
						_player.velocity, _player.state_machine.current.name])
		var on: Vector3 = _player.global_position - body.global_position
		var rode: bool = absf(on.y) < 0.6 and Vector2(on.x, on.z).length() < 2.0 and lowest > -0.6
		var inward: Vector2 = (AXIS - Vector2(top.x, top.z)).normalized()
		for frame: int in 80:
			_steer(inward)
			await get_tree().physics_frame
		_steer(Vector2.ZERO)
		for frame: int in 25:      # ausrollen lassen, dann erst messen
			await get_tree().physics_frame
		var here: Vector3 = _player.global_position
		var off: float = Vector2(here.x - top.x, here.z - top.z).length()
		var out: bool = off > 2.8 and absf(here.y - top.y) < 1.5 and _player.is_on_floor()
		_failed += int(not (rode and out))
		print("%s  %s: %.0f m hoch (von %.1f auf %.1f), mitgefahren %s, oben ausgestiegen %s (%.1f m von der Plattform, Höhe %.1f)" % ["OK    " if rode and out else "FEHLER",
				lift.name, top.y - base[lift].y, base[lift].y, top.y, rode, out, off, here.y])
	print("AUFZÜGE geprüft: %d, Fehler: %d" % [lifts.size(), _failed])
	get_tree().quit()


func _steer(dir: Vector2) -> void:
	var cam: Camera3D = get_viewport().get_camera_3d()
	var f: Vector3 = -cam.global_basis.z
	var r: Vector3 = cam.global_basis.x
	_press(&"move_right", dir.dot(Vector2(r.x, r.z).normalized()))
	_press(&"move_left", -dir.dot(Vector2(r.x, r.z).normalized()))
	_press(&"move_forward", dir.dot(Vector2(f.x, f.z).normalized()))
	_press(&"move_back", -dir.dot(Vector2(f.x, f.z).normalized()))


func _press(action: StringName, strength: float) -> void:
	if strength > 0.05:
		Input.action_press(action, minf(strength, 1.0))
	else:
		Input.action_release(action)
