@tool
extends Node3D
## Ranken-Wand in beliebiger Größe: skaliert das Modell (3 × 6 m) und den Kletterbereich passend.

@export var height: float = 6.0:
	set(v):
		height = v
		_apply()
@export var width: float = 3.0:
	set(v):
		width = v
		_apply()
@export var air_grab: bool = true:
	set(v):
		air_grab = v
		_apply()


func _ready() -> void:
	_apply()


func _apply() -> void:
	var m: Node3D = get_node_or_null(^"Model") as Node3D
	var c: Climbable = get_node_or_null(^"Climbable") as Climbable
	if m:
		m.scale = Vector3(width / 3.0, height / 6.0, 1.0)
	if c:
		c.height = height
		c.width = width
		c.air_grab = air_grab
