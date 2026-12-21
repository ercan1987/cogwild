class_name LedgeAssist
extends Node
## Kantenhilfe: Verpasst Rusty eine begehbare Kante um bis zu ledge_assist_height (0,4 m),
## wird er sanft auf die Kante geschoben statt an der Wand hängen zu bleiben.

@export var probe_forward: float = 0.7
@export var nudge_forward: float = 0.3


func try_step_up(p: Player) -> bool:
	if not p.is_on_wall() or p.velocity.y > 4.0:
		return false
	var dir: Vector3 = p.move_input.normalized() if p.move_input.length() > 0.3 else Vector3.ZERO
	if dir == Vector3.ZERO:
		return false
	if p.get_wall_normal().dot(dir) > -0.4:
		return false
	var reach: float = p.movement.ledge_assist_height
	var feet: Vector3 = p.global_position
	var from: Vector3 = feet + dir * probe_forward + Vector3.UP * (reach + 0.05)
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(from, from + Vector3.DOWN * (reach + 0.1), 1, [p.get_rid()])
	var hit: Dictionary = p.get_world_3d().direct_space_state.intersect_ray(q)
	if hit.is_empty():
		return false
	var top: float = (hit.position as Vector3).y
	var n: Vector3 = hit.normal
	if n.y < cos(deg_to_rad(p.movement.max_floor_angle_deg)) or top <= feet.y + 0.02 or top - feet.y > reach:
		return false
	if _head_blocked(p, Vector3(feet.x, top, feet.z) + dir * nudge_forward):
		return false
	p.global_position = Vector3(feet.x, top + 0.02, feet.z) + dir * nudge_forward
	p.velocity.y = 0.0
	return true


func _head_blocked(p: Player, pos: Vector3) -> bool:
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(pos + Vector3.UP * 0.1, pos + Vector3.UP * 1.7, 1, [p.get_rid()])
	return not p.get_world_3d().direct_space_state.intersect_ray(q).is_empty()
