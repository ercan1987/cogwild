extends Node
## Prüft die Lauffläche des Bergs unter dem Hauptweg: Für jeden Wegpunkt aus tools/tests/berg_weg.txt wird der Boden von oben
## gesucht und mit der Sollhöhe verglichen; dazu die Stufe zum Vorgänger. Meldet Löcher, Kanten und Hindernisse.
## godot --headless --path . res://tools/tests/berg_boden.tscn

const SCENE: String = "res://scenes/levels/berg.tscn"
const ROUTE: String = "res://tools/tests/berg_weg.txt"


func _ready() -> void:
	var level: Node3D = (load(SCENE) as PackedScene).instantiate() as Node3D
	add_child(level)
	await get_tree().physics_frame
	await get_tree().physics_frame
	var space: PhysicsDirectSpaceState3D = level.get_world_3d().direct_space_state
	var before: float = 0.0
	var bad: int = 0
	var index: int = 0
	for line: String in FileAccess.get_file_as_string(ROUTE).split("\n", false):
		var p: PackedFloat64Array = line.split_floats(",")
		var at: Vector3 = Vector3(p[0], p[1], p[2])
		var query: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(at + Vector3(0.0, 2.4, 0.0), at - Vector3(0.0, 12.0, 0.0), 1)
		var hit: Dictionary = space.intersect_ray(query)
		var ground: float = (hit["position"] as Vector3).y if not hit.is_empty() else -999.0
		var what: String = String((hit["collider"] as Node).get_parent().name) + "/" + String((hit["collider"] as Node).name) if not hit.is_empty() else "nichts"
		if index > 3 and (absf(ground - at.y) > 1.0 or absf(ground - before) > 1.75):      # die ersten Punkte liegen auf dem Steg und im Sand
			bad += 1
			print("STELLE %d (%.1f, %.1f, %.1f): Boden %.2f (%+.2f zum Soll, %+.2f zum Vorgänger) auf %s" % [index, at.x, at.y, at.z, ground, ground - at.y, ground - before, what])
		before = ground
		index += 1
	print("BODEN geprüft: %d Punkte, auffällig: %d" % [index, bad])
	get_tree().quit()
