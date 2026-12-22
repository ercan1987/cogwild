class_name TimeVisibility
extends Node3D
## Zeigt seine Kinder nur zu bestimmten Tageszeiten (z. B. Glühpilze nachts) – samt Kollision.
## invert = true: sichtbar zu allen anderen Zeiten.

@export var phases: PackedInt32Array = [3]
@export var invert: bool = false
@export var pop_time: float = 0.4

var _shown: bool = true


func _ready() -> void:
	EventBus.world_time_changed.connect(func(p: int) -> void: _apply(p, true))
	_apply(WorldClock.phase, false)


func is_shown() -> bool:
	return _shown


func _apply(phase: int, smooth: bool) -> void:
	var on: bool = (phase in phases) != invert
	if on == _shown and smooth:
		return
	_shown = on
	_set_collision(self, not on)
	if on:
		visible = true
		if smooth:
			scale = Vector3.ONE * 0.05
			create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(self, "scale", Vector3.ONE, pop_time)
	elif smooth:
		var t: Tween = create_tween().set_trans(Tween.TRANS_SINE)
		t.tween_property(self, "scale", Vector3.ONE * 0.05, pop_time * 0.6)
		t.tween_callback(func() -> void: visible = false; scale = Vector3.ONE)
	else:
		visible = false


func _set_collision(n: Node, off: bool) -> void:
	for c: Node in n.get_children():
		if c is CollisionShape3D:
			(c as CollisionShape3D).set_deferred(&"disabled", off)
		elif c is Area3D:
			(c as Area3D).set_deferred(&"monitoring", not off)
		_set_collision(c, off)
