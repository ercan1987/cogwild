class_name ContextTip
extends Node3D
## Kontext-Hilfe genau dann, wenn man sie braucht: Kommt Rusty in den Umkreis, ruft Pip einmalig
## die Zeile "tip_id" (z. B. „V zielt, Klick spuckt eine Mutter“). Gemerkt wird das im Tagebuch.
## "after" (optional): erst, wenn dieses Triggerable erledigt ist; "until": nicht mehr, wenn es erledigt ist.

@export var tip_id: String = ""
@export var radius: float = 4.0
@export var height: float = 4.0
@export var after: NodePath
@export var until: NodePath


func _physics_process(_delta: float) -> void:
	if tip_id == "" or GameState.journal.has(tip_id):
		set_physics_process(false)
		return
	if not _done(after, true) or _done(until, false):
		return
	var p: Player = get_tree().get_first_node_in_group(&"player") as Player
	if p == null or p.input_locked:
		return
	var d: Vector3 = p.global_position - global_position
	if Vector2(d.x, d.z).length() < radius and absf(d.y) < height:
		GameState.note_hint(tip_id)
		EventBus.callout_requested.emit(tip_id)


func _done(path: NodePath, empty: bool) -> bool:
	if path.is_empty():
		return empty
	var t: Triggerable = get_node_or_null(path) as Triggerable
	return t != null and t.is_completed
