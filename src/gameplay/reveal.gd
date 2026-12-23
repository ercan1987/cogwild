class_name Reveal
extends Node3D
## Unsichtbar (ohne Kollision), bis trigger() kommt – dann tauchen die Kinder dauerhaft auf.
## Für Abkürzungen, die man sich verdient (z. B. Ranken nach dem ersten Aufstieg).


func _ready() -> void:
	visible = false
	_collision(self, true)


func trigger() -> void:
	if visible:
		return
	visible = true
	_collision(self, false)
	scale = Vector3.ONE * 0.05
	create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(self, "scale", Vector3.ONE, 0.5)


func _collision(n: Node, off: bool) -> void:
	for c: Node in n.get_children():
		if c is CollisionShape3D:
			(c as CollisionShape3D).set_deferred(&"disabled", off)
		elif c is Area3D:
			(c as Area3D).set_deferred(&"monitoring", not off)
		_collision(c, off)
