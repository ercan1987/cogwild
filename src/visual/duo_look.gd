@tool
class_name DuoLook
extends Node3D
## Das Spiel-Duo: Marlo mit Odette im Rucksack. Holt das Modell als Kind „Modell“ (PC: helden.glb, Browser und Handy: das
## ausgedünnte helden_leicht.glb), bewegt Marlos Mund und Odettes Schnabel (Formschlüssel) und gleicht das Federlicht für
## Browser und Handy an. Die Körper bewegt der AnimationPlayer des Modells.

const SHAPES: Dictionary[StringName, Array] = {&"Mund_zu": ["Marlo_Fell", "Marlo_Mund"], &"Schnabel_auf": ["Odette_Fell", "Odette_Mund"]}

## Marlos Mund: 0 = geschlossen, 1 = weit offen (wie gezeichnet).
@export_range(0.0, 1.0) var mouth_open: float = 0.2:
	set(value):
		mouth_open = clampf(value, 0.0, 1.0)
		_show(&"Mund_zu", 1.0 - mouth_open)
## Odettes Schnabel: 0 = geschlossen, 1 = weit offen.
@export_range(0.0, 1.0) var beak_open: float = 0.0:
	set(value):
		beak_open = clampf(value, 0.0, 1.0)
		_show(&"Schnabel_auf", beak_open)
@export var feather: ShaderMaterial
@export_file("*.glb") var model_pc: String = "res://assets/models/helden/helden.glb"
## Gleiche Knochen, Netznamen und Animationen, rund ein Viertel der Dreiecke (tools/blender/helden/light.py).
@export_file("*.glb") var model_simple: String = "res://assets/models/helden/helden_leicht.glb"


func _enter_tree() -> void:
	if has_node(^"Modell"):
		return
	var model: Node3D = (load(model_simple if _simple() else model_pc) as PackedScene).instantiate() as Node3D
	model.name = "Modell"
	add_child(model)   # ohne Besitzer: wird nicht in die Szene gespeichert


func _ready() -> void:
	if feather and _simple():
		feather.set_shader_parameter(&"light_scale", 0.75)
	_show(&"Mund_zu", 1.0 - mouth_open)
	_show(&"Schnabel_auf", beak_open)


func _simple() -> bool:
	return not Engine.is_editor_hint() and RenderingServer.get_current_rendering_method() != "forward_plus"


func _show(shape: StringName, value: float) -> void:
	if not is_inside_tree():
		return
	for part: String in SHAPES[shape]:
		var mesh: MeshInstance3D = find_child(part, true, false) as MeshInstance3D
		var index: int = mesh.find_blend_shape_by_name(shape) if mesh else -1
		if index >= 0:
			mesh.set_blend_shape_value(index, value)
