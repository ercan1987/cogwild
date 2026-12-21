class_name Crank
extends Triggerable
## Schwere Kurbel: jeder Ramm-Faust-Treffer dreht sie ein Stück weiter. Nach "turns_needed" Treffern
## ist sie aufgezogen und ruft reward_method am Ziel auf. Mit unwind_time dreht sie danach zurück
## und ruft reset_method – so entstehen zeitkritische Aufgaben (Leuchtturm).

@export var hit_radius: float = 1.2
@export var turns_needed: int = 3
@export var reward_target: NodePath
@export var reward_method: StringName = &"trigger"
@export var reset_method: StringName = &"untrigger"
@export var unwind_time: float = 0.0

@onready var _handle: Node3D = $Model/handle

var _turns: int = 0


func _ready() -> void:
	add_to_group(&"hittable")


func hit_position() -> Vector3:
	return global_position + Vector3.UP * 1.0


func on_hit(by: Node) -> void:
	if is_completed or PlayerCombat.attack_kind(by) != &"ram":
		return
	_turns += 1
	create_tween().tween_property(_handle, "rotation:y", _handle.rotation.y - TAU / turns_needed, 0.3).set_trans(Tween.TRANS_BACK)
	if _turns >= turns_needed:
		complete()


func _on_completed() -> void:
	_call(reward_method)
	if unwind_time > 0.0:
		get_tree().create_timer(unwind_time).timeout.connect(_unwind)


func _unwind() -> void:
	create_tween().tween_property(_handle, "rotation:y", 0.0, 1.0)
	_turns = 0
	reset()
	_call(reset_method)


func _call(method: StringName) -> void:
	var t: Node = get_node_or_null(reward_target)
	if t and t.has_method(method):
		t.call(method)
