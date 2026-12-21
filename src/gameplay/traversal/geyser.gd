class_name Geyser
extends Area3D
## Geysir / Blasloch: blubbert, bricht dann aus und trägt Rusty in der Fontäne bis zur Spitze ("height").
## Zyklus: Ruhe -> Vorwarnung (Blasen) -> Ausbruch.

@export var height: float = 10.0
@export var lift_speed: float = 13.0
@export var calm_time: float = 2.2
@export var warn_time: float = 0.8
@export var erupt_time: float = 2.2
@export var offset: float = 0.0  ## Zeitversatz, damit mehrere Geysire nicht gleichzeitig spucken

@onready var _column: Node3D = $Column
@onready var _bubbles: CPUParticles3D = $Bubbles

var _t: float = 0.0


func _ready() -> void:
	collision_layer = 0
	collision_mask = 2
	monitorable = false
	_t = offset
	_column.scale = Vector3(1, 0.01, 1)


func erupting() -> bool:
	return fmod(_t, calm_time + warn_time + erupt_time) >= calm_time + warn_time


func _physics_process(delta: float) -> void:
	_t += delta
	var phase: float = fmod(_t, calm_time + warn_time + erupt_time)
	_bubbles.emitting = phase >= calm_time
	var goal: float = height if erupting() else 0.01
	_column.scale.y = move_toward(_column.scale.y, goal, (40.0 if erupting() else 25.0) * delta)
	_column.visible = _column.scale.y > 0.05
	if not erupting():
		return
	for b: Node3D in get_overlapping_bodies():
		var p: Player = b as Player
		if p == null or p.global_position.y > global_position.y + _column.scale.y:
			continue
		if p.state_machine.state_name() in [&"Idle", &"Move", &"Swim", &"Dive"]:
			p.state_machine.transition_to(&"Air", {"launch": lift_speed})
		elif p.velocity.y < lift_speed:
			p.velocity.y = move_toward(p.velocity.y, lift_speed, 60.0 * delta)
			p.flutter_used = false
