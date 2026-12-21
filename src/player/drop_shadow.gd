class_name DropShadow
extends Node3D
## Blob-Schatten direkt unter dem Spieler – per senkrechtem Strahl, unabhängig vom Sonnenwinkel.
## Wird kleiner und blasser, je höher der Spieler ist.

@export var max_distance: float = 40.0
@export var min_scale: float = 0.45
@export var shrink_per_meter: float = 0.06

var _owner_body: CollisionObject3D


func _ready() -> void:
	top_level = true
	_owner_body = get_parent() as CollisionObject3D


func _physics_process(_delta: float) -> void:
	if _owner_body == null:
		return
	var origin: Vector3 = _owner_body.global_position + Vector3.UP * 0.3
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(origin, origin + Vector3.DOWN * max_distance, 1, [_owner_body.get_rid()])
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(q)
	visible = not hit.is_empty() and _owner_body.is_visible_in_tree()
	if hit.is_empty():
		return
	var n: Vector3 = hit.normal
	var height: float = origin.y - (hit.position as Vector3).y
	var s: float = clampf(1.0 - height * shrink_per_meter, min_scale, 1.0)
	var x: Vector3 = n.cross(Vector3.FORWARD)
	if x.length() < 0.1:
		x = Vector3.RIGHT
	x = x.normalized()
	var z: Vector3 = x.cross(n).normalized()
	global_transform = Transform3D(Basis(x, n, z).scaled(Vector3(s, 1.0, s)), (hit.position as Vector3) + n * 0.03)
