class_name Cannonball
extends Node3D
## Kanonenkugel der Krabbe: fliegt im Bogen, platzt beim Aufschlag und trifft Rusty im Umkreis.

@export var blast_radius: float = 1.4

var _v: Vector3
var _g: float = 20.0
var _t: float = 0.0

@onready var _mesh: Node3D = $Mesh
@onready var _puff: CPUParticles3D = $Puff


func launch(from: Vector3, v: Vector3, g: float) -> void:
	global_position = from
	_v = v
	_g = g


func _physics_process(delta: float) -> void:
	if not _mesh.visible:
		return
	_t += delta
	_v.y -= _g * delta
	var to: Vector3 = global_position + _v * delta
	var q: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(global_position, to, 1 | 2)
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(q)
	if not hit.is_empty() or _t > 6.0:
		global_position = hit.position if not hit.is_empty() else to
		_explode()
	else:
		global_position = to


func _explode() -> void:
	_mesh.visible = false
	_puff.restart()
	var p: Player = get_tree().get_first_node_in_group(&"player") as Player
	if p and p.global_position.distance_to(global_position) < blast_radius + 0.5:
		p.damage.take_hit(1, global_position)
	get_tree().create_timer(1.0).timeout.connect(queue_free)
