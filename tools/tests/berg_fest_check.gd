extends Node
## Abgleich „was man sieht“ gegen „worauf man steht“: Für ein Raster aus Punkten fällt je ein Strahl von oben durch alle sichtbaren
## Flächen (Gelände und Bauten, als Dreiecksnetz auf einer eigenen Ebene) und durch alle Stoßflächen. Gemeldet wird, wo eine
## flache sichtbare Fläche keine Stoßfläche hat (durchfallen), wo beide mehr als 0,7 m auseinander liegen (versatz) und wo eine
## Stoßfläche unsichtbar ist (man steht in der Luft).
## Aufruf (braucht einen echten Renderer, kopflos liefern die Netze keine Dreiecke):
##   godot --rendering-driver opengl3 res://tools/tests/berg_fest_check.tscn -- <ausgabe.csv> [schritt=1.5] [radius=190] [szene=…]

const SEEN: int = 1 << 19
const TOL: float = 0.7        # ab hier zählt ein Höhenunterschied als Versatz
const FAR: float = 3.0        # ab hier gibt es gar kein Gegenstück
const SKIP: PackedStringArray = ["Teich", "Fall", "Laub", "Wolke", "Wasser", "Gischt"]
const MAX_HITS: int = 10

var _space: PhysicsDirectSpaceState3D
var _level: Node3D


func _ready() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	var out: String = args[0] if args.size() > 0 else "/tmp/fest.csv"
	var step: float = 1.5
	var radius: float = 190.0
	var scene: String = "res://scenes/levels/berg.tscn"
	for a: String in args:
		if a.begins_with("schritt="): step = float(a.trim_prefix("schritt="))
		if a.begins_with("radius="): radius = float(a.trim_prefix("radius="))
		if a.begins_with("szene="): scene = a.trim_prefix("szene=")
	var level: Node3D = (load(scene) as PackedScene).instantiate() as Node3D
	add_child(level)
	_level = level
	for i: int in 6:
		await get_tree().process_frame
	var made: int = 0
	for n: Node in level.find_children("*", "MeshInstance3D", true, false):
		if not _outside(level, n):
			made += _mirror(n as MeshInstance3D)
	print("Sichtbare Netze als Dreiecksflächen: ", made)
	for i: int in 3:
		await get_tree().physics_frame
	_space = level.get_world_3d().direct_space_state
	for a: String in args:                                     # punkt=x,z: nur diese Säule ausgeben
		if a.begins_with("punkt="):
			var c: PackedStringArray = a.trim_prefix("punkt=").split(",")
			print("PUNKT ", a, "\n  sichtbar ", _column(float(c[0]), float(c[1]), SEEN), "\n  fest ", _column(float(c[0]), float(c[1]), 1))
	var f: FileAccess = FileAccess.open(out, FileAccess.WRITE)
	f.store_line("art,x,y,z,netz,abstand,darueber")
	var n: int = int(radius / step)
	var found: Dictionary = {"durchfallen": 0, "unsichtbar": 0}
	for ix: int in range(-n, n + 1):
		for iz: int in range(-n, n + 1):
			var x: float = ix * step
			var z: float = iz * step
			if x * x + z * z > radius * radius:
				continue
			var seen: Array[Dictionary] = _column(x, z, SEEN)
			var hard: Array[Dictionary] = _column(x, z, 1)
			for s: Dictionary in seen:
				var gap: float = _gap(hard, s.y)
				if s.up and s.y > 0.4 and gap > TOL:
					var kind: String = "durchfallen" if gap > FAR else "versatz"
					f.store_line("%s,%.1f,%.1f,%.1f,%s,%.1f,%d" % [kind, x, s.y, z, s.name, gap, seen.find(s)])
					found[kind] = int(found.get(kind, 0)) + 1
			for h: Dictionary in hard:
				if h.up and h.y > 0.4 and _gap(seen, h.y) > FAR:
					f.store_line("unsichtbar,%.1f,%.1f,%.1f,%s,9,%d" % [x, h.y, z, h.name, hard.find(h)])
					found["unsichtbar"] += 1
	f.close()
	print("FERTIG ", found, " -> ", out)
	get_tree().quit()


## Nicht geprüft: Fernform, Pflanzen, Figuren, Effekte – sie sind mit Absicht nicht fest oder stehen nur für die Ferne da.
func _outside(level: Node, n: Node) -> bool:
	var top: Node = n
	while top.get_parent() != level:
		top = top.get_parent()
	return (top.name as String) in ["Fernform", "Bewuchs", "Player", "CameraRig", "Effekte", "Einstiegsflug", "Meer", "Hud"] or n.get_parent() is CharacterBody3D


## Dreiecksfläche zu einem sichtbaren Netz auf der Prüf-Ebene (auch für ausgeblendete Nah-Sektoren).
func _mirror(mi: MeshInstance3D) -> int:
	if mi.mesh == null:
		return 0
	for word: String in SKIP:                                  # Wasser, Laub und Wolken sind mit Absicht nicht fest
		if (mi.name as String).begins_with(word):
			return 0
	var shape: ConcavePolygonShape3D = mi.mesh.create_trimesh_shape()
	if shape == null or shape.get_faces().is_empty():
		return 0
	var body: StaticBody3D = StaticBody3D.new()
	body.name = ("Sicht_%s" % mi.name) if mi.get_parent().name == &"Modell" else ("Sicht_%s" % str(_level.get_path_to(mi)).replace("/", "|").left(70))
	body.collision_layer = SEEN
	body.collision_mask = 0
	var cs: CollisionShape3D = CollisionShape3D.new()
	cs.shape = shape
	body.add_child(cs)
	add_child(body)
	body.global_transform = mi.global_transform
	return 1


## Alle Flächen unter (x, z), von oben nach unten: Höhe, zeigt nach oben?, Name.
func _column(x: float, z: float, mask: int) -> Array[Dictionary]:
	var hits: Array[Dictionary] = []
	var top: float = 420.0
	for i: int in MAX_HITS:
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(Vector3(x, top, z), Vector3(x, -6.0, z), mask)
		q.collide_with_areas = false
		var r: Dictionary = _space.intersect_ray(q)
		if r.is_empty():
			break
		var c: Node = r.collider as Node
		hits.append({"y": (r.position as Vector3).y, "up": (r.normal as Vector3).y > 0.8, "name": str(c.get_parent().name, "/", c.name) if mask == 1 else str(c.name)})
		top = (r.position as Vector3).y - 0.05
	return hits


## Abstand zur nächsten Fläche der anderen Art in dieser Säule (99, wenn es keine gibt).
func _gap(list: Array[Dictionary], y: float) -> float:
	var best: float = 99.0
	for d: Dictionary in list:
		best = minf(best, absf(float(d.y) - y))
	return best
