@tool
class_name OtterLook
extends Node3D
## Marlos Aussehen: bewegt den Mund. Der Formschlüssel „Mund_zu“ (tools/blender/marlo/jaw.py) liegt auf Fell und Mundteilen.

const MOUTH_SHAPE: StringName = &"Mund_zu"
const MOUTH_PARTS: Array[String] = ["Marlo_Fell", "Marlo_Mund"]

## Mund: 0 = geschlossen, 1 = weit offen (wie gezeichnet). Zum Sprechen und Fressen von außen animieren.
@export_range(0.0, 1.0) var mouth_open: float = 1.0:
	set(value):
		mouth_open = clampf(value, 0.0, 1.0)
		_show_mouth()


func _ready() -> void:
	_show_mouth()


func _show_mouth() -> void:
	if not is_inside_tree():
		return
	for part: String in MOUTH_PARTS:
		var mesh: MeshInstance3D = get_node_or_null("Modell/" + part) as MeshInstance3D
		var shape: int = mesh.find_blend_shape_by_name(MOUTH_SHAPE) if mesh else -1
		if shape >= 0:
			mesh.set_blend_shape_value(shape, 1.0 - mouth_open)
