class_name BreakableRock
extends Triggerable
## Rissiger Felsen: nur die Ramm-Faust sprengt ihn (andere Angriffe lassen ihn kurz wackeln).
## Danach ist der Weg frei und er meldet completed (z. B. für einen LogicCounter).

@export var hit_radius: float = 1.0
@export var accepts: PackedStringArray = ["ram"]

@onready var _model: Node3D = $Model
@onready var _body: StaticBody3D = $Body
@onready var _debris: CPUParticles3D = $Debris


func _ready() -> void:
	add_to_group("hittable")


func hit_position() -> Vector3:
	return global_position + Vector3.UP * 0.9


func on_hit(by: Node) -> void:
	if not String(PlayerCombat.attack_kind(by)) in accepts:
		var t: Tween = create_tween()
		t.tween_property(_model, "position:x", 0.08, 0.04)
		t.tween_property(_model, "position:x", 0.0, 0.25).set_trans(Tween.TRANS_ELASTIC)
		return
	complete()


func _on_completed() -> void:
	remove_from_group("hittable")
	_debris.restart()
	EventBus.camera_shake.emit(0.3)
	_body.process_mode = Node.PROCESS_MODE_DISABLED
	_body.collision_layer = 0
	var t: Tween = create_tween()
	t.tween_property(_model, "scale", Vector3(1.2, 0.2, 1.2), 0.12)
	t.tween_callback(_model.hide)
