extends "res://tools/tests/play_base.gd"
## Erste Füllung der Schultern (tools/levelgen/berg/zone_schultern.py): Steht alles auf dem Boden und frei? Dazu die Kette
## „alle Wichtel einer Schulter = Zahnrad“ und ein Sprungpilz mit der echten Steuerung. Orte: tools/tests/berg_fuell_orte.json.
##   godot --headless --fixed-fps 60 res://tools/tests/berg_fuell_check.tscn
## Was verbaut ist, steht am Ende als Liste da – die Namen gehören in AUS in zone_schultern.py.

const SCENE: String = "res://scenes/levels/berg.tscn"


func _ready() -> void:
	CameraFlight.allowed = false
	lv = (load(SCENE) as PackedScene).instantiate() as Node3D
	add_child(lv)
	await _wait(1.0)
	p = lv.get_node(^"Player") as Player
	rig = lv.get_node(^"CameraRig") as CameraRig
	var space: PhysicsDirectSpaceState3D = lv.get_world_3d().direct_space_state
	var ball: SphereShape3D = SphereShape3D.new()
	var bad: PackedStringArray = []
	var places: Array = JSON.parse_string(FileAccess.get_file_as_string("res://tools/tests/berg_fuell_orte.json"))
	for o: Array in places:
		var at: Vector3 = Vector3(o[2], o[3], o[4])
		var kind: String = o[1]
		var down: Dictionary = space.intersect_ray(PhysicsRayQueryParameters3D.create(at + Vector3(0, 0.4, 0), at + Vector3(0, -2.2, 0), 1))
		var grounded: bool = kind == "luft" or (not down.is_empty() and at.y - (down.position as Vector3).y < (1.6 if kind == "sammel" else 0.6))
		ball.radius = 1.1 if kind == "station" else 0.35
		var q: PhysicsShapeQueryParameters3D = PhysicsShapeQueryParameters3D.new()
		q.shape = ball
		q.transform = Transform3D(Basis.IDENTITY, at + Vector3(0, 1.5 if kind in ["station", "stand"] else 0.0, 0))
		q.collision_mask = 1
		var blocked: bool = false
		for hit: Dictionary in space.intersect_shape(q, 4):
			blocked = blocked or not lv.get_node(String(o[0])).is_ancestor_of(hit.collider)
		if not grounded or blocked:
			bad.append(String(o[0]).get_file() + (" (schwebt)" if not grounded else " (verbaut)"))
	_ok("Alle %d Orte der Füllung stehen auf dem Boden und frei" % places.size(), bad.is_empty(), ", ".join(bad))
	var gear: Node3D = lv.get_node(^"Schulter1/S1Zahnrad") as Node3D
	_ok("Zahnrad der Schulter ist anfangs versteckt", not gear.visible)
	for w: Node in lv.get_node(^"Schulter1").find_children("S1Wichtel?", "", false, false):
		await _put((w as Node3D).global_position + Vector3(0, 0.3, 0), 0.25)      # einsammeln wie im Spiel: hinstellen
	await _wait(0.6)
	_ok("Alle Wichtel einer Schulter eingesammelt: Zahnrad erscheint", gear.visible)
	var pad: Node3D = lv.get_node(^"Schulter0/S0Pilz0") as Node3D
	var prize: Node3D = lv.get_node(^"Schulter0/S0Pilz0Lohn") as Node3D
	var kind_of: StringName = prize.get(&"kind")
	var had: int = GameState.count(kind_of)
	await _put(pad.global_position + Vector3(0, 1.2, 0))
	await _bounce(pad, prize.global_position, pad.global_position.y + 2.0, Vector3.ZERO)
	await _walk(prize.global_position, 3.0)
	await _wait(0.4)
	_ok("Sprungpilz in der Scharte trägt auf die Kante zur Belohnung", GameState.count(kind_of) == had + 1 or not is_instance_valid(prize), "Höhe %.1f, Pilz auf %.1f" % [p.global_position.y, pad.global_position.y])
	_report("Füllung der Schultern")
	get_tree().quit(1 if fails > 0 else 0)
