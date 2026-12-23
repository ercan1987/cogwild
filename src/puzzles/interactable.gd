class_name Interactable
extends Triggerable
## Basis für alles, was man mit "Benutzen" (F) bedient: Hebel, Kurbeln, Drehräder, Halterungen, Schilder.
## Zeigt in Reichweite einen Hinweis; bei mehreren Objekten in Reichweite reagiert nur das nächste.
## who: 0 = nur Rusty, 1 = nur Pip (allein unterwegs), 2 = beide.

@export var prompt_id: String = "prompt_benutzen"
@export var radius: float = 2.2
@export var who: int = 0
@export var active: bool = true
@export var prompt_height: float = 2.0

var _prompt: Label3D


func _ready() -> void:
	add_to_group(&"interactable")
	_setup()
	_prompt = Label3D.new()
	_prompt.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_prompt.no_depth_test = true
	_prompt.font_size = 40
	_prompt.outline_size = 10
	_prompt.position = Vector3.UP * prompt_height
	_prompt.text = DialogueDB.line(prompt_id).get("text", "F") if DialogueDB.has_line(prompt_id) else "F"
	_prompt.visible = false
	add_child(_prompt)


## Für Unterklassen statt _ready.
func _setup() -> void:
	pass


func _process(_delta: float) -> void:
	_prompt.visible = is_near() and can_use() and _is_nearest()
	if _prompt.visible and Input.is_action_just_pressed(&"interact"):
		_interact(Interactable.actor(get_tree()))
	elif _prompt.visible and Input.is_action_just_pressed(&"attack"):
		_interact_alt(Interactable.actor(get_tree()))


## Wer gerade gesteuert wird: Pip (allein) oder Rusty.
static func actor(tree: SceneTree) -> Node3D:
	var pip: Node3D = tree.get_first_node_in_group(&"pip_active") as Node3D
	return pip if pip else tree.get_first_node_in_group(&"player") as Node3D


## Sichtbarer Hinweistext (für den Touch-Knopf), sonst leer.
func prompt_text() -> String:
	return _prompt.text if _prompt and _prompt.visible else ""


func is_near() -> bool:
	if not active:
		return false
	var a: Node3D = Interactable.actor(get_tree())
	if a == null or (who == 0 and a.is_in_group(&"pip_active")) or (who == 1 and not a.is_in_group(&"pip_active")):
		return false
	var p: Player = a as Player
	if p and p.input_locked:
		return false
	var d: Vector3 = a.global_position - global_position
	return Vector2(d.x, d.z).length() < radius and absf(d.y) < 2.5


func distance_to_actor() -> float:
	var a: Node3D = Interactable.actor(get_tree())
	return a.global_position.distance_to(global_position) if a else INF


## Unterklassen können die Benutzung zeitweise verbieten (z. B. Halterung ohne passenden Gegenstand).
func can_use() -> bool:
	return true


func _is_nearest() -> bool:
	var mine: float = distance_to_actor()
	for n: Node in get_tree().get_nodes_in_group(&"interactable"):
		var o: Interactable = n as Interactable
		if o != self and o.is_near() and o.can_use() and o.distance_to_actor() < mine:
			return false
	return true


## Die eigentliche Handlung.
func _interact(_by: Node3D) -> void:
	pass


## Zweite Handlung mit "Hieb" (z. B. Kurbel zurückdrehen); normalerweise nichts.
func _interact_alt(_by: Node3D) -> void:
	pass


func set_prompt(text: String) -> void:
	if _prompt:
		_prompt.text = text


## Kurze Meldung mitten im Bild (Text aus data/dialogues.csv).
func say(id: String) -> void:
	EventBus.hud_message.emit(id)
