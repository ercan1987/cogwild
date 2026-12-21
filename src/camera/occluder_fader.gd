class_name OccluderFader
extends Node
## Blendet Objekte zwischen Kamera und Spieler weich aus und danach wieder ein.
## Toon-/Greybox-Shader: Raster-Ausblenden über den Per-Instanz-Wert "fade" (keine Sortierfehler).
## Andere Materialien: Fallback über GeometryInstance3D.transparency.

@export var max_occluders: int = 4
@export var fade_speed: float = 6.0

var rig: CameraRig
var _levels: Dictionary = {}  # GeometryInstance3D -> aktueller Ausblend-Wert


func update_occluders(cam_pos: Vector3, target: Node3D, transparency: float) -> void:
	var found: Array[GeometryInstance3D] = _find(cam_pos, target)
	var step: float = fade_speed * rig.get_process_delta_time()
	for g: GeometryInstance3D in found:
		if not _levels.has(g):
			_levels[g] = 0.0
	for g: Variant in _levels.keys():
		if not is_instance_valid(g):
			_levels.erase(g)
			continue
		var geo: GeometryInstance3D = g as GeometryInstance3D
		var goal: float = transparency if geo in found else 0.0
		var v: float = move_toward(_levels[geo], goal, step)
		_apply(geo, v)
		if v <= 0.0 and goal <= 0.0:
			_levels.erase(geo)
		else:
			_levels[geo] = v


func _find(cam_pos: Vector3, target: Node3D) -> Array[GeometryInstance3D]:
	var found: Array[GeometryInstance3D] = []
	var exclude: Array[RID] = [(target as CollisionObject3D).get_rid()]
	var to: Vector3 = target.global_position + Vector3.UP * 0.9
	var space: PhysicsDirectSpaceState3D = rig.get_world_3d().direct_space_state
	for i in max_occluders:
		var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(cam_pos, to, 1, exclude)
		var hit: Dictionary = space.intersect_ray(q)
		if hit.is_empty():
			break
		exclude.append(hit.rid)
		var geo: GeometryInstance3D = _geometry_of(hit.collider as Node)
		if geo and not geo.is_in_group("no_fade"):
			found.append(geo)
	return found


func _apply(g: GeometryInstance3D, v: float) -> void:
	if _uses_fade_shader(g):
		g.set_instance_shader_parameter(&"fade", v)
	else:
		g.transparency = v


func _uses_fade_shader(g: GeometryInstance3D) -> bool:
	var m: Material = g.material_override
	if m == null and g is CSGPrimitive3D:
		m = (g as CSGPrimitive3D).get(&"material") as Material
	if m == null and g is MeshInstance3D and (g as MeshInstance3D).mesh:
		m = (g as MeshInstance3D).get_active_material(0)
	return m is ShaderMaterial


## Collider selbst, eins seiner Kinder oder (bei importierten Baukasten-Modellen) ein Geschwister.
func _geometry_of(n: Node) -> GeometryInstance3D:
	if n is GeometryInstance3D:
		return n as GeometryInstance3D
	for c: Node in n.get_children():
		if c is GeometryInstance3D:
			return c as GeometryInstance3D
	var parent: Node = n.get_parent()
	if parent:
		for c: Node in parent.get_children():
			if c is GeometryInstance3D:
				return c as GeometryInstance3D
	return null
