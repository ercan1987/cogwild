class_name Bobber
extends Node3D
## Lässt etwas sanft schaukeln (Boote, Fässer im Wasser, Bojen, Schilder im Wind).

@export var roll: float = 4.0     ## Grad
@export var pitch: float = 2.5
@export var heave: float = 0.15   ## m auf und ab
@export var period: float = 3.0

var _base: Transform3D
var _t: float = 0.0


func _ready() -> void:
	_base = transform
	_t = randf() * period


func _process(delta: float) -> void:
	_t += delta
	var w: float = TAU * _t / period
	transform = _base
	rotate_object_local(Vector3.FORWARD, deg_to_rad(roll) * sin(w))
	rotate_object_local(Vector3.RIGHT, deg_to_rad(pitch) * sin(w * 0.7 + 1.0))
	position.y = _base.origin.y + heave * sin(w * 1.3)
