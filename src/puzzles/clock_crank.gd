class_name ClockCrank
extends Interactable
## Zeiger-Kurbel: stellt die Inseluhr eine Tageszeit weiter. Der Zeiger am Modell zeigt die Zeit an.

@export var hand_path: NodePath = ^"Model/Hand"
@export var cooldown: float = 1.2

var _wait: float = 0.0


func _setup() -> void:
	prompt_id = "prompt_kurbel"
	EventBus.world_time_changed.connect(_show_time)
	_show_time(WorldClock.phase)


func _physics_process(delta: float) -> void:
	_wait = maxf(0.0, _wait - delta)


func can_use() -> bool:
	return _wait <= 0.0


func _interact(_by: Node3D) -> void:
	_wait = cooldown
	WorldClock.advance()
	EventBus.camera_shake.emit(0.08)
	say(WorldClock.name_id())


func _show_time(phase: int) -> void:
	var hand: Node3D = get_node_or_null(hand_path) as Node3D
	if hand:
		create_tween().set_trans(Tween.TRANS_BACK).tween_property(hand, "rotation:z", phase * TAU / 4.0, 0.6)
