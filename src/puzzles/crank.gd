class_name Crank
extends Triggerable
## Schwere Kurbel: jeder Ramm-Faust-Treffer dreht sie ein Stück weiter. Nach "turns_needed" Treffern
## ist sie aufgezogen und ruft reward_method am Ziel auf. Mit unwind_time läuft sie danach sichtbar ab
## und ruft am Ende reset_method – so entstehen zeitkritische Aufgaben (Leuchtturm, Flut in der Grotte).
## show_timer zeigt die Restzeit am Bildschirm; in den letzten Sekunden tickt sie.

@export var hit_radius: float = 1.2
@export var turns_needed: int = 3
@export var reward_target: NodePath
@export var reward_method: StringName = &"trigger"
@export var reset_method: StringName = &"untrigger"
@export var unwind_time: float = 0.0
@export var show_timer: bool = false
@export var tick_below: float = 10.0

@onready var _handle: Node3D = $Model/handle

var _turns: int = 0
var _left: float = 0.0
var _total: float = 0.0


func _ready() -> void:
	add_to_group(&"hittable")
	set_process(false)


## Läuft ab: Der Griff dreht langsam zurück, die Restzeit zählt herunter.
func _process(delta: float) -> void:
	var before: float = _left
	_left -= delta
	if _total - _left > 0.4:                                   # erst wenn der letzte Dreh ausgeschwungen ist
		_handle.rotation.y = -TAU * maxf(_left, 0.0) / _total
	if show_timer and ceili(_left) != ceili(before):            # einmal je Sekunde: Anzeige, zum Schluss mit Ticken
		EventBus.minigame_timer.emit(maxf(_left, 0.0), _left > 0.0)
		if _left > 0.0 and _left < tick_below:
			EventBus.sfx_requested.emit("tick")
	if _left <= 0.0:
		set_process(false)
		_unwind()


func _exit_tree() -> void:
	if show_timer and is_processing():
		EventBus.minigame_timer.emit(0.0, false)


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
		_total = unwind_time
		_left = unwind_time
		set_process(true)
		if show_timer:
			EventBus.minigame_timer.emit(_left, true)


func _unwind() -> void:
	_handle.rotation.y = 0.0
	_turns = 0
	reset()
	_call(reset_method)


func _call(method: StringName) -> void:
	var t: Node = get_node_or_null(reward_target)
	if t and t.has_method(method):
		t.call(method)
