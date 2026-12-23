class_name RewardMover
extends AnimatableBody3D
## Belohnung für Rätsel: bewegt sich beim Auslösen weich um "offset" (z. B. Tor fährt hoch,
## Plattform taucht auf). Wird vom LogicCounter über trigger() aufgerufen.

@export var offset: Vector3 = Vector3(0, 3, 0)
@export var duration: float = 1.2
@export var shake: float = 0.1
## Kamera zeigt kurz, wie sich das bewegt (für Belohnungen, die Rusty sonst nicht sieht).
@export var showcase: float = 0.0

var _triggered: bool = false
var _home: Vector3
var _tween: Tween


func _ready() -> void:
	_home = position


func trigger() -> void:
	if _triggered:
		return
	_triggered = true
	EventBus.camera_shake.emit(shake)
	_move_to(_home + offset)
	EventBus.progress_changed.emit()
	if showcase > 0.0:
		EventBus.showcase_requested.emit(self, showcase)


## Zurück in die Ausgangslage (z. B. wenn eine Kurbel zurückdreht).
func untrigger() -> void:
	if not _triggered:
		return
	_triggered = false
	_move_to(_home)


func _move_to(goal: Vector3) -> void:
	if _tween:
		_tween.kill()
	_tween = create_tween().set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN_OUT)
	_tween.tween_property(self, "position", goal, duration)
