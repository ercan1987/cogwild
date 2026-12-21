class_name NutProjectile
extends Node3D
## Eine gespuckte Mutter: fliegt mit leichter Schwerkraft, prallt an Wänden ab und verschwindet,
## trifft "hittable"-Ziele in ihrer Nähe (die Ziele erkennen den Typ "nut").

@export var gravity: float = 9.0
@export var lifetime: float = 2.5
@export var hit_radius: float = 0.35

var velocity: Vector3 = Vector3.ZERO
var _shooter: Node3D
var _t: float = 0.0
var _hit: Dictionary = {}


func _ready() -> void:
	add_to_group(&"nut")


func launch(from: Vector3, vel: Vector3, shooter: Node3D) -> void:
	global_position = from
	velocity = vel
	_shooter = shooter


func _physics_process(delta: float) -> void:
	_t += delta
	if _t > lifetime:
		queue_free()
		return
	velocity.y -= gravity * delta
	var to: Vector3 = global_position + velocity * delta
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(global_position, to, 1)
	if _shooter is CollisionObject3D:
		q.exclude = [(_shooter as CollisionObject3D).get_rid()]
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(q)
	_check_targets(global_position, to)
	if not hit.is_empty():
		global_position = hit.position
		velocity = velocity.bounce(hit.normal) * 0.3
		lifetime = minf(lifetime, _t + 0.4)
	else:
		global_position = to
	rotation.x += delta * 18.0


func _check_targets(a: Vector3, b: Vector3) -> void:
	for n: Node in get_tree().get_nodes_in_group(&"hittable"):
		if _hit.has(n) or not n is Node3D:
			continue
		var r: float = n.get("hit_radius") if n.get("hit_radius") != null else 0.5
		var center: Vector3 = PlayerCombat.target_point(n)
		var p: Vector3 = Geometry3D.get_closest_point_to_segment(center, a, b)
		if p.distance_to(center) <= r + hit_radius:
			_hit[n] = true
			n.call("on_hit", self)
			queue_free()
			return
