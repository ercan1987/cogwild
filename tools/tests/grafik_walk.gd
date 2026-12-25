extends Node
## Prüft die Lauffläche der Grafikprobe: setzt die Figur an mehreren Stellen ab und meldet, auf welcher Höhe sie landet.
## godot --headless --path . res://tools/tests/grafik_walk.tscn -- x,z x,z ...   (Spielkoordinaten)

const SCENE: String = "res://scenes/levels/grafikprobe.tscn"


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var level: Node3D = (load(SCENE) as PackedScene).instantiate() as Node3D
	add_child(level)
	var player: Player = level.get_node(^"Player") as Player
	await get_tree().create_timer(1.5).timeout
	print("START %.2f %.2f %.2f Boden %s Zustand %s" % [player.global_position.x, player.global_position.y, player.global_position.z, player.is_on_floor(), player.state_machine.current.name])
	for a: String in OS.get_cmdline_user_args():
		var p: PackedFloat64Array = a.split_floats(",")
		player.global_position = Vector3(p[0], 24.0, p[1])
		player.velocity = Vector3.ZERO
		await get_tree().create_timer(2.2).timeout
		print("ORT %.2f %.2f -> Höhe %.2f Boden %s Zustand %s" % [p[0], p[1], player.global_position.y, player.is_on_floor(), player.state_machine.current.name])
	get_tree().quit()
