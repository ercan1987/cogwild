class_name PoseButton
extends Button
## Knopf auf der Figurenbühne: schaltet Odette zwischen Stehen und Schweben um.

@export var bird: NodePath
@export var text_fly: String = ""
@export var text_stand: String = ""


func _ready() -> void:
	pressed.connect(_toggle)
	_label()


func _toggle() -> void:
	var b: BirdLook = get_node(bird) as BirdLook
	b.flying = not b.flying
	_label()


func _label() -> void:
	text = text_stand if (get_node(bird) as BirdLook).flying else text_fly
