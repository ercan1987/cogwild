extends Node
## Dichte-Messung (nur lokal): Wie weit ist es von jedem begehbaren Punkt der Insel bis zur nächsten Aktion
## (Sammelobjekt, Kiste, Kletter-/Sprung-Mechanik, Gegner, Tier, Rätsel, Figur)? Ziel: fast überall < 8 m.
const STEP: float = 3.0
const NEAR: float = 8.0

func _ready() -> void:
	_run.call_deferred()

func _interactive(n: Node) -> bool:
	var s: Script = n.get_script() as Script
	if s == null or not n is Node3D: return false
	var path: String = s.resource_path
	return path.begins_with("res://src/gameplay/") or path.begins_with("res://src/puzzles/") or path.begins_with("res://src/npc")

func _run() -> void:
	var lv: Node3D = (load("res://scenes/levels/klapperklippen.tscn") as PackedScene).instantiate()
	add_child(lv)
	await get_tree().create_timer(0.8).timeout
	var pts: PackedVector3Array = []
	for n: Node in lv.find_children("*", "", true, false):
		if _interactive(n) and not n is WaterVolume and n.name != "LevelInfo":
			pts.append((n as Node3D).global_position)
	var space: PhysicsDirectSpaceState3D = lv.get_world_3d().direct_space_state
	var total: int = 0
	var good: int = 0
	var holes: Dictionary = {}
	var x: float = -84.0
	while x <= 84.0:
		var z: float = -84.0
		while z <= 84.0:
			var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3(x, 60, z), Vector3(x, -5, z), 1)
			var hit: Dictionary = space.intersect_ray(q)
			var in_arena: bool = Vector2(x - 44.0, z - 38.0).length() < 14.0  # Boss-Arena zählt nicht
			if not hit.is_empty() and hit.position.y > 0.9 and (hit.normal as Vector3).y > 0.7 and not in_arena and hit.position.y < 45.0:
				total += 1
				var best: float = 999.0
				for p: Vector3 in pts: best = minf(best, p.distance_to(hit.position))
				if best < NEAR: good += 1
				else:
					var key: Vector3i = Vector3i(int(floor(x / 12.0)), int(round(hit.position.y / 4.0)), int(floor(z / 12.0)))
					holes[key] = int(holes.get(key, 0)) + 1
			z += STEP
		x += STEP
	print("DICHTE %d Aktionen, %d von %d Punkten (%.0f %%) haben eine Aktion in < %.0f m" % [pts.size(), good, total, 100.0 * good / maxi(total, 1), NEAR])
	var keys: Array = holes.keys()
	keys.sort_custom(func(a: Vector3i, b: Vector3i) -> bool: return holes[a] > holes[b])
	for k: Vector3i in keys.slice(0, 25):
		print("LEER  um (%4d, y~%2d, %4d): %d Punkte" % [k.x * 12 + 6, k.y * 4, k.z * 12 + 6, holes[k]])
	get_tree().quit()
