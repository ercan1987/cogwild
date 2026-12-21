class_name Rotator
extends AnimatableBody3D
## Dreht sich gleichmäßig um eine lokale Achse (Mühlenflügel, Drehplattformen). Rusty fährt mit.

@export var axis: Vector3 = Vector3(0, 0, 1)
@export var degrees_per_second: float = 14.0


func _physics_process(delta: float) -> void:
	rotate_object_local(axis.normalized(), deg_to_rad(degrees_per_second) * delta)
