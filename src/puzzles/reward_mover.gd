class_name RewardMover
extends AnimatableBody3D
## Belohnung für Rätsel: bewegt sich beim Auslösen weich um "offset" (z. B. Tor fährt hoch,
## Plattform taucht auf). Wird vom LogicCounter über trigger() aufgerufen.

@export var offset: Vector3 = Vector3(0, 3, 0)
@export var duration: float = 1.2
@export var shake: float = 0.1

var _triggered: bool = false


func trigger() -> void:
	if _triggered:
		return
	_triggered = true
	EventBus.camera_shake.emit(shake)
	var t: Tween = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	t.tween_property(self, "position", position + offset, duration)
