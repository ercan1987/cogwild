class_name OccluderFader
extends Node
## Macht Objekte zwischen Kamera und Spieler halbdurchsichtig und blendet sie danach wieder ein.

@export var max_occluders: int = 4

var rig: CameraRig
var _faded: Array[GeometryInstance3D] = []


func update_occluders(cam_pos: Vector3, target: Node3D, transparency: float) -> void:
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
		if geo:
			found.append(geo)
	for g: GeometryInstance3D in _faded:
		if is_instance_valid(g) and not g in found:
			g.transparency = 0.0
	for g: GeometryInstance3D in found:
		g.transparency = transparency
	_faded = found


func _geometry_of(n: Node) -> GeometryInstance3D:
	if n is GeometryInstance3D:
		return n as GeometryInstance3D
	for c: Node in n.get_children():
		if c is GeometryInstance3D:
			return c as GeometryInstance3D
	return null
