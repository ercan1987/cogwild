@tool
class_name Waterfall
extends Node3D
## Wasserfall (oder flach gelegt: Bach). Der Knoten sitzt an der Oberkante in der Mitte, das Wasser fällt nach -Y.

@export var width: float = 4.0:
	set(v):
		width = v
		_apply()
@export var height: float = 10.0:
	set(v):
		height = v
		_apply()
@export var splash: bool = true:
	set(v):
		splash = v
		_apply()


func _ready() -> void:
	_apply()


func _apply() -> void:
	var fall: MeshInstance3D = get_node_or_null(^"Fall") as MeshInstance3D
	if fall == null:
		return
	(fall.mesh as QuadMesh).size = Vector2(width, height)
	fall.position = Vector3(0, -height * 0.5, 0)
	fall.set_instance_shader_parameter(&"size", Vector2(width, height))
	var p: CPUParticles3D = get_node_or_null(^"Splash") as CPUParticles3D
	if p:
		p.position = Vector3(0, -height + 0.2, 0.4)
		p.emission_box_extents = Vector3(width * 0.45, 0.2, 0.4)
		p.emitting = splash
		p.visible = splash
