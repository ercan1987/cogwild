@tool
class_name MaterialSlots
extends Node
## Weist den Netzen eines importierten Modells ihre Materialien zu (Name des Netzes -> Material).
## Per Skript statt als Änderung an den Modell-Unterknoten: solche Änderungen gehen beim Export verloren.

@export var model: NodePath
@export var slots: Dictionary[String, Material] = {}
## Netze, die keinen Schatten werfen (z. B. ein Hut, der sonst das Gesicht verdunkelt).
@export var no_shadow: Array[String] = []


func _ready() -> void:
	var root: Node = get_node_or_null(model)
	if root == null:
		return
	for part: String in slots:
		var mesh: MeshInstance3D = root.get_node_or_null(part) as MeshInstance3D
		if mesh:
			mesh.material_override = slots[part]
		else:
			push_error("MaterialSlots: Netz fehlt: " + part)
	for part: String in no_shadow:
		var mesh: MeshInstance3D = root.get_node_or_null(part) as MeshInstance3D
		if mesh:
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
