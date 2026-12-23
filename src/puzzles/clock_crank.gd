class_name ClockCrank
extends Interactable
## Zeiger-Kurbel: F stellt die Inseluhr eine Tageszeit weiter, Hieb eine zurück. Der Hinweis zeigt
## vorher, wohin es geht; der Zeiger am Modell zeigt die aktuelle Zeit.

@export var hand_path: NodePath = ^"Model/Hand"
@export var cooldown: float = 1.2

var _wait: float = 0.0


func _setup() -> void:
	prompt_id = "prompt_kurbel"
	EventBus.world_time_changed.connect(_show_time)
	_show_time.call_deferred(WorldClock.phase)   # Hinweis-Text gibt es erst nach _setup


func _physics_process(delta: float) -> void:
	_wait = maxf(0.0, _wait - delta)


func can_use() -> bool:
	return _wait <= 0.0


func _interact(_by: Node3D) -> void:
	_turn(1)


func _interact_alt(_by: Node3D) -> void:
	_turn(-1)


func _turn(dir: int) -> void:
	_wait = cooldown
	WorldClock.set_phase(WorldClock.phase + dir)
	EventBus.camera_shake.emit(0.08)
	say(WorldClock.name_id())


func _show_time(phase: int) -> void:
	set_prompt("F: Uhr weiter → %s\nHieb: zurück → %s" % [DialogueDB.line(WorldClock.name_id(posmod(phase + 1, 4))).text, DialogueDB.line(WorldClock.name_id(posmod(phase - 1, 4))).text])
	var hand: Node3D = get_node_or_null(hand_path) as Node3D
	if hand:
		create_tween().set_trans(Tween.TRANS_BACK).tween_property(hand, "rotation:z", phase * TAU / 4.0, 0.6)
