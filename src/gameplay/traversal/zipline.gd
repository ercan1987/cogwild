@tool
class_name Zipline
extends Node3D
## Seilrutsche vom Knoten (Startpfosten-Spitze) zu "end_point" (lokal). Am Start hängt ein Griff:
## Wer ihn im Sprung berührt oder dort Springen drückt, saust am Seil entlang bergab.

@export var end_point: Vector3 = Vector3(0, -6, -20):
	set(v):
		end_point = v
		_update_cable()

@onready var _grab: Area3D = $Grab
@onready var _cable: MeshInstance3D = $Cable


func _ready() -> void:
	_update_cable()
	if Engine.is_editor_hint():
		return
	_grab.collision_layer = 0
	_grab.collision_mask = 2
	_grab.monitorable = false


func start_global() -> Vector3:
	return global_position


func end_global() -> Vector3:
	return to_global(end_point)


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint():
		return
	for b: Node3D in _grab.get_overlapping_bodies():
		var p: Player = b as Player
		if p == null or p.input_locked or p.state_machine.state_name() == &"Zipline" \
				or p.global_position.distance_to(start_global()) > 2.9:
			continue
		if p.state_machine.state_name() in [&"Air", &"Flutter"] or Input.is_action_just_pressed(&"jump"):
			p.state_machine.transition_to(&"Zipline", {"line": self})


func _update_cable() -> void:
	var cable: MeshInstance3D = get_node_or_null(^"Cable") as MeshInstance3D
	if cable == null:
		return
	var length: float = end_point.length()
	if length < 0.01:
		return
	(cable.mesh as CylinderMesh).height = length
	cable.position = end_point * 0.5
	var dir: Vector3 = end_point / length
	var side: Vector3 = dir.cross(Vector3.UP if absf(dir.y) < 0.99 else Vector3.RIGHT).normalized()
	cable.basis = Basis(side, dir, side.cross(dir))
