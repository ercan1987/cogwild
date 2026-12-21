class_name FishJumper
extends Node3D
## Springender Fisch: macht ab und zu einen Bogen aus dem Wasser (mit Spritzer) – reine Atmosphäre.

@export var interval_min: float = 2.5
@export var interval_max: float = 6.0
@export var jump_height: float = 1.6
@export var jump_length: float = 3.0

@onready var _fish: Node3D = $Fish
@onready var _splash: CPUParticles3D = $Splash

var _t: float = 0.0
var _next: float = 1.0
var _jump: float = -1.0


func _ready() -> void:
	_fish.visible = false
	_next = randf_range(0.5, interval_max)


func _process(delta: float) -> void:
	if _jump < 0.0:
		_t += delta
		if _t >= _next:
			_t = 0.0
			_next = randf_range(interval_min, interval_max)
			_jump = 0.0
			rotation.y = randf() * TAU
			_fish.visible = true
			_splash.restart()
		return
	_jump += delta / 0.9
	var k: float = clampf(_jump, 0.0, 1.0)
	_fish.position = Vector3((k - 0.5) * jump_length, sin(k * PI) * jump_height - 0.2, 0)
	_fish.rotation.z = lerpf(0.9, -0.9, k)
	if _jump >= 1.0:
		_jump = -1.0
		_fish.visible = false
		_splash.position = _fish.position
		_splash.restart()
