class_name ConditionLever
extends Interactable
## Hebel, der nur unter Bedingungen wirkt: bestimmte Becken müssen leer sein, eine bestimmte
## Tageszeit muss herrschen. Sonst erklärt eine Meldung, was fehlt. Wirkt einmal (oder immer wieder: once=false).

@export var need_empty: Array[NodePath] = []
@export var need_phase: int = -1
@export var fail_basin_id: String = "hebel_becken_voll"
@export var fail_phase_id: String = "hebel_falsche_zeit"
@export var reward_targets: Array[NodePath] = []
@export var reward_method: StringName = &"trigger"
@export var once: bool = true
@export var handle_path: NodePath = ^"Model/Handle"


func _setup() -> void:
	prompt_id = "prompt_hebel"


func can_use() -> bool:
	return not (once and is_completed)


func _interact(_by: Node3D) -> void:
	for p: NodePath in need_empty:
		var b: WaterBasin = get_node(p) as WaterBasin
		if b.full or b.busy:
			_wiggle()
			say(fail_basin_id)
			return
	if need_phase >= 0 and not WorldClock.is_phase(need_phase):
		_wiggle()
		say(fail_phase_id)
		return
	EventBus.sfx_requested.emit("switch")
	complete()


## Wirkung hier (nicht in _interact), damit ein Speicherstand sie beim Laden wiederherstellt.
func _on_completed() -> void:
	var h: Node3D = get_node_or_null(handle_path) as Node3D
	if h:
		create_tween().set_trans(Tween.TRANS_BACK).tween_property(h, "rotation:x", -1.0, 0.4)
	for p: NodePath in reward_targets:
		var t: Node = get_node_or_null(p)
		if t and t.has_method(reward_method):
			t.call(reward_method)


func _wiggle() -> void:
	var h: Node3D = get_node_or_null(handle_path) as Node3D
	if h:
		var t: Tween = create_tween()
		t.tween_property(h, "rotation:x", -0.3, 0.1)
		t.tween_property(h, "rotation:x", 0.0, 0.15)
