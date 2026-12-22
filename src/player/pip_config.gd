class_name PipConfig
extends Resource
## Bewegungswerte für Pip allein (Röhren, enge Gänge). Im Inspector live justierbar.

@export var walk_speed: float = 3.2
@export var accel_time: float = 0.12
@export var jump_height: float = 1.0
@export var time_to_apex: float = 0.28
@export var glide_fall_speed: float = 1.2
@export var max_fall_speed: float = 14.0
@export var turn_speed: float = 14.0


func gravity() -> float:
	return 2.0 * jump_height / (time_to_apex * time_to_apex)


func jump_velocity() -> float:
	return 2.0 * jump_height / time_to_apex
