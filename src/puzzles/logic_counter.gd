@tool
class_name LogicCounter
extends Triggerable
## No-Code-Rätsellogik: Zählt, wie viele "sources" (Triggerables) erledigt sind.
## Ist "required_count" erreicht (0 = alle), wird "reward_method" auf "reward_target" aufgerufen
## (z. B. Tor öffnen, Zahnrad erscheinen lassen) und der Zähler meldet selbst completed –
## so lassen sich Zähler auch verketten.

@export var sources: Array[NodePath] = []:
	set(v):
		sources = v
		update_configuration_warnings()
@export var required_count: int = 0
@export var reward_target: NodePath:
	set(v):
		reward_target = v
		update_configuration_warnings()
@export var reward_method: StringName = &"trigger"

var _done: Dictionary = {}


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	for path: NodePath in sources:
		var src: Triggerable = get_node_or_null(path) as Triggerable
		if src == null:
			push_warning("%s: Quelle %s ist kein Triggerable" % [name, path])
			continue
		src.completed.connect(_on_source_completed)


func needed() -> int:
	return sources.size() if required_count <= 0 else mini(required_count, sources.size())


func progress() -> int:
	return _done.size()


func _on_source_completed(src: Triggerable) -> void:
	_done[src] = true
	if is_completed or _done.size() < needed():
		return
	var target: Node = get_node_or_null(reward_target)
	if target and target.has_method(reward_method):
		target.call(reward_method)
	complete()


func _get_configuration_warnings() -> PackedStringArray:
	var w: PackedStringArray = []
	if sources.is_empty():
		w.append("Keine Quellen (sources) eingetragen.")
	if reward_target.is_empty():
		w.append("Kein Belohnungs-Ziel (reward_target) gesetzt.")
	return w
