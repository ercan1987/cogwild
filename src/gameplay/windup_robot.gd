class_name WindupRobot
extends Triggerable
## Aufzieh-Roboter: steht abgelaufen und traurig herum. Ein Treffer zieht ihn auf – er hüpft vor Freude,
## zählt als gerettet (Zähler "robot") und düst davon. 5 gerettete Roboter = 1 Zahnrad (per LogicCounter).

var kind: StringName = &"robot"  ## damit LevelInfo die Roboter mitzählt
@export var hit_radius: float = 0.7

@onready var _visual: Node3D = $Visual
@onready var _key: Node3D = $Visual/Model/key
@onready var _sparkle: CPUParticles3D = $Sparkle

var _t: float = 0.0


func _ready() -> void:
	add_to_group(&"hittable")
	add_to_group(&"collectible")
	_t = randf() * 10.0


func hit_position() -> Vector3:
	return global_position + Vector3.UP * 0.5


func _process(delta: float) -> void:
	_t += delta
	if is_completed:
		_key.rotation.z += delta * 20.0
		return
	_visual.rotation.z = sin(_t * 1.3) * 0.12  # müdes Schwanken
	_key.rotation.z += delta * 0.4


func on_hit(_by: Node) -> void:
	complete()


func _on_completed() -> void:
	remove_from_group(&"hittable")
	EventBus.collectible_picked.emit(kind, global_position)
	_sparkle.restart()
	_visual.rotation.z = 0.0
	var t: Tween = create_tween()
	for i in 3:
		t.tween_property(_visual, "position:y", 0.7, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		t.tween_property(_visual, "position:y", 0.0, 0.18).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	t.tween_property(_visual, "position:y", 8.0, 0.8).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	t.parallel().tween_property(_visual, "scale", Vector3(0.2, 0.2, 0.2), 0.8)
	t.tween_callback(_visual.hide)
