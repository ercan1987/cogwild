class_name BrunoCage
extends Triggerable
## Brunos Käfig: das Vorhängeschloss mit dem Bohrer-Stampfer knacken. Der Käfig hebt sich, Bruno bedankt
## sich und schaltet die Ramm-Faust frei. Danach steht er als Gesprächspartner da.

@export var dialogue_ids: PackedStringArray = []
@export var lock_radius: float = 2.6

@onready var _cage: Node3D = $Model/cage
@onready var _lock: Node3D = $Model/padlock
@onready var _bruno: NpcBase = $Bruno


func _ready() -> void:
	add_to_group(&"poundable")
	_bruno.talk_enabled = false
	EventBus.dialogue_finished.connect(_on_dialogue_finished)


func hit_position() -> Vector3:
	return global_position + global_basis * Vector3(0, 1.4, -1.55)


func on_pound(by: Node) -> void:
	if is_completed or (by as Node3D).global_position.distance_to(hit_position()) > lock_radius:
		return
	remove_from_group(&"poundable")
	var t: Tween = create_tween()
	t.tween_property(_lock, "position", _lock.position + Vector3(0, 3, 0), 0.4).set_trans(Tween.TRANS_QUAD)
	t.parallel().tween_property(_lock, "scale", Vector3.ZERO, 0.4)
	t.tween_property(_cage, "position:y", 6.0, 1.0).set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_IN)
	t.tween_callback(func() -> void:
		_cage.hide()
		$Model/CageBody.process_mode = Node.PROCESS_MODE_DISABLED
		EventBus.dialogue_requested.emit(dialogue_ids, self))


func _on_dialogue_finished(source: Node) -> void:
	if source != self:
		return
	GameState.unlock(&"ram_fist")
	_bruno.talk_enabled = true
	_bruno.complete()
	complete()
