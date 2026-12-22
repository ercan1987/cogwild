class_name NpcBase
extends Triggerable
## Nebenfigur: dreht sich zu Rusty, zeigt in Reichweite "F Reden" und startet dann einen Dialog.
## Nach dem ersten kompletten Gespräch meldet sie completed (z. B. für einen LogicCounter, der
## ein Zahnrad erscheinen lässt); danach gibt es die "repeat_ids".

@export var dialogue_ids: PackedStringArray = []
@export var repeat_ids: PackedStringArray = []
@export var talk_radius: float = 3.2
@export var turn_speed: float = 5.0
@export var bob_height: float = 0.04
@export var talk_enabled: bool = true

@onready var _visual: Node3D = $Visual
@onready var _prompt: Label3D = $Prompt

var _talking: bool = false
var _t: float = 0.0


func _ready() -> void:
	add_to_group(&"npc")
	_prompt.visible = false
	EventBus.dialogue_finished.connect(_on_dialogue_finished)


func _process(delta: float) -> void:
	_t += delta
	_visual.position.y = absf(sin(_t * 2.2)) * bob_height
	var p: Player = get_tree().get_first_node_in_group(&"player") as Player
	if p == null:
		return
	var to: Vector3 = p.global_position - global_position
	var near: bool = Vector2(to.x, to.z).length() < talk_radius and absf(to.y) < 2.5
	_prompt.visible = near and talk_enabled and not _talking and not p.input_locked
	if near or _talking:
		var goal: float = atan2(-to.x, -to.z)
		_visual.rotation.y = lerp_angle(_visual.rotation.y, goal - rotation.y, 1.0 - exp(-turn_speed * delta))
	if _prompt.visible and Input.is_action_just_pressed(&"interact"):
		_talk()


## Sichtbarer Hinweistext (für den Touch-Knopf), sonst leer.
func prompt_text() -> String:
	return _prompt.text if _prompt.visible else ""


func _talk() -> void:
	var ids: PackedStringArray = repeat_ids if is_completed and not repeat_ids.is_empty() else dialogue_ids
	if ids.is_empty():
		return
	_talking = true
	EventBus.dialogue_requested.emit(ids, self)


func _on_dialogue_finished(source: Node) -> void:
	if source != self:
		return
	_talking = false
	complete()
