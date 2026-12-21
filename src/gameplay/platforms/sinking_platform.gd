class_name SinkingPlatform
extends AnimatableBody3D
## Sinkende Plattform (Seerose, Treibgut): sinkt langsam, solange Rusty draufsteht, und taucht wieder auf.

@export var sink_speed: float = 0.7
@export var max_sink: float = 1.4
@export var rise_speed: float = 1.2
@export var bob: float = 0.06

@onready var _detector: Area3D = $Detector

var _home: Vector3
var _sink: float = 0.0
var _t: float = 0.0


func _ready() -> void:
	_home = position
	_t = randf() * 6.0
	_detector.collision_layer = 0
	_detector.collision_mask = 2


func _physics_process(delta: float) -> void:
	_t += delta
	var loaded: bool = false
	for b: Node3D in _detector.get_overlapping_bodies():
		loaded = loaded or (b is Player and (b as Player).is_on_floor())
	_sink = move_toward(_sink, max_sink if loaded else 0.0, (sink_speed if loaded else rise_speed) * delta)
	position = _home + Vector3(0, -_sink + sin(_t * 1.7) * bob, 0)
	rotation.y += delta * 0.1
