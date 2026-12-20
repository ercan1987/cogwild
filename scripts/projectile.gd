extends Node3D
## Gespuckte Mutter.

var vel := Vector3.ZERO
var life := 2.0


func launch(pos: Vector3, v: Vector3) -> void:
	global_position = pos
	vel = v
	var n := B.make_nut(self)
	n.scale = Vector3.ONE * 1.3


func _physics_process(delta: float) -> void:
	life -= delta
	if life <= 0.0:
		queue_free()
		return
	vel.y -= 12.0 * delta
	var from := global_position
	var to := from + vel * delta
	rotation.x += delta * 15.0
	for n in get_tree().get_nodes_in_group("hittable"):
		if is_instance_valid(n) and (n as Node3D).global_position.distance_to(to) < (n.get("hit_radius") if n.get("hit_radius") != null else 1.1):
			n.hit(self, "nut")
			_die()
			return
	var q := PhysicsRayQueryParameters3D.create(from, to, 1)
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit:
		global_position = hit.position
		_die()
		return
	global_position = to


func _die() -> void:
	B.poof(get_parent(), global_position, Color(0.85, 0.85, 0.9, 0.9), 8, 0.25)
	Audio.sfx_at("bonk", global_position, 1.4, -6.0)
	queue_free()
