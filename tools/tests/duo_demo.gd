extends Node
## Vorführung der Duo-Animationen im Level mit fest eingespielten Eingaben. Gedacht für den Filmexport von Godot:
## godot --path . --write-movie <datei.avi> --fixed-fps 30 --resolution 960x540 res://tools/tests/duo_demo.tscn -- [level] [kameraabstand] [kamerahöhe]
## Ablauf: stehen, gehen, laufen, Sprung mit Flattern, Wende-Rutscher, ducken, schleichen, Salto, Krallenhieb, Stampfer, Jubel.

const PLAN: Array[Array] = [   # [Sekunde, Aktion, gedrückt (1/0), Stärke]
	[3.2, &"move_forward", 1, 0.42], [4.8, &"move_forward", 1, 1.0], [6.4, &"jump", 1, 1.0], [6.75, &"jump", 0, 0.0], [6.85, &"jump", 1, 1.0], [7.7, &"jump", 0, 0.0],
	[8.9, &"move_forward", 0, 0.0], [8.9, &"move_back", 1, 1.0], [10.1, &"move_back", 0, 0.0], [11.0, &"crouch", 1, 1.0], [12.0, &"move_back", 1, 1.0], [13.3, &"move_back", 0, 0.0],
	[13.5, &"jump", 1, 1.0], [13.6, &"jump", 0, 0.0], [13.6, &"crouch", 0, 0.0], [15.4, &"attack", 1, 1.0], [15.5, &"attack", 0, 0.0], [16.2, &"jump", 1, 1.0], [16.5, &"jump", 0, 0.0],
	[16.55, &"crouch", 1, 1.0], [16.7, &"crouch", 0, 0.0], [18.0, &"jubel", 1, 1.0], [21.0, &"ende", 1, 1.0]]

var _time: float = 0.0
var _next: int = 0


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var level: Node = (load("res://scenes/levels/%s.tscn" % (args[0] if args.size() > 0 else "trainingsplatz")) as PackedScene).instantiate()
	add_child(level)
	if level.has_node(^"DebugOverlay"):
		level.get_node(^"DebugOverlay").set(&"visible", false)
	var rig: CameraRig = level.find_children("*", "CameraRig", true, false).front() as CameraRig
	if rig and args.size() > 1:
		rig.config = rig.config.duplicate() as CameraConfig
		rig.config.distance = float(args[1])
		if args.size() > 2:
			rig.config.pivot_height = float(args[2])


func _physics_process(delta: float) -> void:
	_time += delta
	while _next < PLAN.size() and _time >= float(PLAN[_next][0]):
		var step: Array = PLAN[_next]
		_next += 1
		var player: Player = get_tree().get_first_node_in_group(&"player") as Player
		print("%.2f %s %s  Zustand %s" % [_time, step[1], step[2], player.state_machine.get(&"current").name if player and player.state_machine.get(&"current") else "?"])
		if step[1] == &"jubel":
			EventBus.gear_celebration_started.emit(null)
		elif step[1] == &"ende":
			get_tree().quit()
		elif int(step[2]) == 1:
			Input.action_press(step[1], float(step[3]))
		else:
			Input.action_release(step[1])
