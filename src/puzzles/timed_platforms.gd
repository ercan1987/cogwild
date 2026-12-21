class_name TimedPlatforms
extends Node3D
## Gruppe von Plattformen (alle Kinder), die erst per trigger() nacheinander ausklappen und mit untrigger()
## wieder einfahren – z. B. die Leuchtturm-Stufen, solange die Kurbel aufgezogen ist.

@export var start_hidden: bool = true
@export var pop_delay: float = 0.06
@export var warn_before_hide: float = 4.0  ## so lange vor dem Einfahren blinken die Stufen

var _shown: bool = false


func _ready() -> void:
	if start_hidden:
		for c: Node in get_children():
			_set_step(c as Node3D, false)


func trigger() -> void:
	_shown = true
	var i: int = 0
	for c: Node in get_children():
		var step: Node3D = c as Node3D
		get_tree().create_timer(i * pop_delay).timeout.connect(func() -> void:
			if _shown:
				_set_step(step, true)
				step.scale = Vector3(0.2, 0.2, 0.2)
				create_tween().tween_property(step, "scale", Vector3.ONE, 0.25).set_trans(Tween.TRANS_BACK))
		i += 1


func untrigger() -> void:
	_shown = false
	for c: Node in get_children():
		_set_step(c as Node3D, false)


func _set_step(step: Node3D, on: bool) -> void:
	step.visible = on
	step.process_mode = Node.PROCESS_MODE_INHERIT if on else Node.PROCESS_MODE_DISABLED
	if step is CollisionObject3D:
		(step as CollisionObject3D).collision_layer = 1 if on else 0
