@tool
class_name MaterialPrefix
extends Node
## Weist allen Netzen eines importierten Modells ihr Material nach dem Anfang des Netznamens zu ("Fels" gilt für Fels_Nord,
## Fels_Mitte ...). Für Gelände, das in viele Netze je Gegend oder Kachel geteilt ist; die Zahl der Netze darf sich zwischen der
## PC-Fassung und der sparsamen Fassung unterscheiden.

@export var model: NodePath
## Namensanfang -> Material. Der längste passende Anfang gewinnt.
@export var slots: Dictionary[String, Material] = {}
## Namensanfänge der Netze, die keinen Schatten werfen (Wasser, flacher Sand).
@export var no_shadow: Array[String] = []


func _ready() -> void:
	var root: Node = get_node_or_null(model)
	if root == null:
		return
	for mesh: MeshInstance3D in root.find_children("*", "MeshInstance3D", true, false):
		var best: String = ""
		for prefix: String in slots:
			if String(mesh.name).begins_with(prefix) and prefix.length() > best.length():
				best = prefix
		if not best.is_empty():
			mesh.material_override = slots[best]
		for prefix: String in no_shadow:
			if String(mesh.name).begins_with(prefix):
				mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
