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
## > 0: Meshes werden ab dieser Entfernung (m) nicht mehr gezeichnet – spart Draw Calls bei Kleinkram.
@export var visibility_end: float = 0.0
## Große zusammenhängende Meshes (z. B. das Insel-Terrain) nie halbdurchsichtig machen, wenn sie vor der Kamera liegen.
@export var no_fade: bool = false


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
		if no_fade and not Engine.is_editor_hint():
			mi.add_to_group(&"no_fade")
		if visibility_end > 0.0 and not Engine.is_editor_hint():
			(mi as MeshInstance3D).visibility_range_end = visibility_end
			(mi as MeshInstance3D).visibility_range_end_margin = 5.0
			(mi as MeshInstance3D).visibility_range_fade_mode = GeometryInstance3D.VISIBILITY_RANGE_FADE_SELF
