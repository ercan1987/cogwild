@tool
class_name RendererModel
extends Node3D
## Holt ein Modell als Kind „Modell“: am PC (Forward+) das volle, im Browser und auf dem Handy das ausgedünnte – gleiche Netznamen,
## weniger Dreiecke. So bleibt die Szene für alle Fassungen dieselbe. Im Editor wird das volle Modell gezeigt.

@export_file("*.glb") var model_pc: String = ""
@export_file("*.glb") var model_simple: String = ""


func _enter_tree() -> void:
	if has_node(^"Modell") or model_pc.is_empty():
		return
	var simple: bool = not Engine.is_editor_hint() and RenderingServer.get_current_rendering_method() != "forward_plus" and not model_simple.is_empty()
	var model: Node3D = (load(model_simple if simple else model_pc) as PackedScene).instantiate() as Node3D
	model.name = "Modell"
	add_child(model)   # ohne Besitzer: wird nicht in die Szene gespeichert
