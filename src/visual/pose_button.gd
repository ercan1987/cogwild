class_name PoseButton
extends Button
## Knopf auf der Figurenbühne: schaltet Odettes Haltungen der Reihe nach durch.

@export var bird: NodePath
## Beschriftung = Haltung, die der nächste Druck zeigt. Einzelne Texte, weil der Export Textlisten in abgeleiteten Szenen verliert.
@export var text_hip: String = ""
@export var text_show: String = ""
@export var text_fly: String = ""


func _ready() -> void:
	pressed.connect(_next)
	_label()


func _next() -> void:
	var b: BirdLook = get_node(bird) as BirdLook
	b.pose = ((b.pose + 1) % BirdLook.PARTS.size()) as BirdLook.Pose
	_label()


func _label() -> void:
	var labels: Array[String] = [text_hip, text_show, text_fly]
	text = labels[((get_node(bird) as BirdLook).pose + 1) % labels.size()]
