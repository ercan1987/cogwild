class_name CollectGoal
extends Triggerable
## Sammelziel für den Rätsel-Baukasten: meldet completed, sobald von einer Sammelsache genug beisammen sind
## (z. B. alle fünf Schraubwichtel eines Gürtels). Ein LogicCounter macht daraus die Belohnung.

@export var kind: StringName = &"wichtel"
## So viele müssen es sein; 0 = alle, die es in der Welt gibt.
@export var needed: int = 0
## Statt zu zählen: genau diese Sammelsachen (z. B. die fünf Wichtel einer Schulter). Fertig, wenn alle eingesammelt sind.
@export var members: Array[NodePath] = []

var _open: PackedStringArray = []


func _ready() -> void:
	if Engine.is_editor_hint():
		return
	if not members.is_empty():
		for path: NodePath in members:
			var m: Node = get_node_or_null(path)
			if m:                                              # fehlt einer schon (Spielstand), zählt er als eingesammelt
				_open.append(str(m.get_path()))
		EventBus.collectible_picked.connect(_on_picked)
		_on_picked.call_deferred(kind, Vector3.ZERO)
		return
	EventBus.collectible_count_changed.connect(_on_count)


func _on_count(changed: StringName, count: int, total: int) -> void:
	var goal: int = needed if needed > 0 else total
	if changed == kind and goal > 0 and count >= goal:
		complete()


## Im Augenblick des Einsammelns prüfen (GameState merkt sich jede eingesammelte Sache sofort).
func _on_picked(_kind: StringName, _where: Vector3) -> void:
	if is_completed:
		return
	for path: String in _open:
		if not GameState.is_taken(path) and get_node_or_null(NodePath(path)) != null:
			return
	complete()
