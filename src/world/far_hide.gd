class_name FarHide
extends Node3D
## Blendet sich aus, wenn die Kamera weiter als "range" entfernt ist (Station am Berg: Gegner, Kisten, Pilze). Das Spiel rechnet
## keine Verdeckung – was hinter dem Berg steht, würde sonst mitgezeichnet. Ausgeblendet heißt nur: nicht gezeichnet.

@export var view_range: float = 50.0
@export var interval: float = 0.4

var _wait: float = 0.0


func _ready() -> void:
	_wait = randf() * interval


func _process(delta: float) -> void:
	_wait -= delta
	if _wait > 0.0:
		return
	_wait = interval
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam:
		visible = cam.global_position.distance_squared_to(global_position) < view_range * view_range
