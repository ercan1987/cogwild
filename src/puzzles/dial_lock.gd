class_name DialLock
extends Triggerable
## Zahlenschloss aus mehreren CodeDials (Kinder). Stimmen alle mit "code" überein, öffnet es sich
## und ruft trigger() an allen reward_targets (Tür, Zahnrad, Gegenstand …).

@export var code: PackedInt32Array = [4, 9, 2]
@export var dials: Array[NodePath] = []
@export var reward_targets: Array[NodePath] = []


func _ready() -> void:
	for p: NodePath in dials:
		(get_node(p) as CodeDial).turned.connect(func(_v: int) -> void: _check())


func _check() -> void:
	if is_completed:
		return
	for i: int in dials.size():
		if (get_node(dials[i]) as CodeDial).value != code[i]:
			return
	complete()


func _on_completed() -> void:
	EventBus.camera_shake.emit(0.15)
	if not GameState.restoring:
		EventBus.hud_message.emit("tresor_offen")
		EventBus.sfx_requested.emit("break")
	for p: NodePath in dials:
		(get_node(p) as CodeDial).locked = true
	for p: NodePath in reward_targets:
		var t: Node = get_node_or_null(p)
		if t and t.has_method(&"trigger"):
			t.call(&"trigger")
