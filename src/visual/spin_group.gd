class_name SpinGroup
extends Node
## Dreht alle Netze eines Modells, deren Name mit einem Vorsatz beginnt, um ihre eigene Hochachse (Zahnräder), lässt sie auf Wunsch
## schweben und gibt ihnen ihr Material.

@export var model: NodePath
@export var prefix: String = "Zahnrad"
@export var material: Material
## Umdrehungen je Sekunde.
@export var turns_per_second: float = 0.35
## Jedes zweite Rad dreht andersherum (ineinandergreifende Räder).
@export var alternate: bool = false
## Auf und ab in Metern (0 = fest) und Dauer einer Schwingung.
@export var bob_height: float = 0.0
@export var bob_seconds: float = 2.4

## Wirft in der vereinfachten Fassung (Browser, Handy) Schatten.
@export var shadows_simple: bool = false

var _parts: Array[Node3D] = []
var _base: PackedFloat32Array = []
var _time: float = 0.0


func _ready() -> void:
	var root: Node = get_node_or_null(model)
	if root == null:
		return
	var simple: bool = RenderingServer.get_current_rendering_method() != "forward_plus"
	for child: Node in root.get_children():
		if child is MeshInstance3D and String(child.name).begins_with(prefix):
			(child as MeshInstance3D).material_override = material
			if simple and not shadows_simple:
				(child as MeshInstance3D).cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_parts.append(child as Node3D)
			_base.append((child as Node3D).position.y)


func _process(delta: float) -> void:
	_time += delta
	for i: int in _parts.size():
		var dir: float = -1.0 if alternate and i % 2 == 1 else 1.0
		_parts[i].rotate_object_local(Vector3.UP, TAU * turns_per_second * dir * delta)
		if bob_height > 0.0:
			_parts[i].position.y = _base[i] + bob_height * sin(TAU * _time / bob_seconds + float(i) * 0.9)
