@tool
class_name MaterialApplier
extends Node
## Setzt ein gemeinsames Material (z. B. den Vertex-Toon-Shader) auf alle Meshes unter "target".
## Praktisch für importierte .glb-Modelle, deren Material nicht direkt editierbar ist.

@export var target: NodePath = ^".."
@export var material: Material:
	set(value):
		material = value
		_apply()


func _ready() -> void:
	_apply()


func _apply() -> void:
	if not is_inside_tree() or material == null:
		return
	var root: Node = get_node_or_null(target)
	if root == null:
		return
	for mi: Node in root.find_children("*", "MeshInstance3D", true, false):
		(mi as MeshInstance3D).material_override = material
