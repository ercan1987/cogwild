class_name PuzzleChain
extends Node
## Aufgabenkette mit Hilfe-System: Schritte (Triggerables) in Lösungsreihenfolge, je Schritt drei
## Hinweis-Stufen in data/dialogues.csv (<hint_prefix><Schritt>_1 … _3: Richtung → Werkzeug → Lösung).
## Taste H: Pip gibt für die nächstgelegene Kette den Tipp zum ersten ungelösten Schritt, bei jedem
## weiteren Druck eine Stufe deutlicher. Gefundene Tipps merkt sich das Rätselbuch (GameState.journal).

@export var steps: Array[NodePath] = []
@export var hint_prefix: String = "hint_moor_"
## Wo die Kette beginnt (z. B. ein Schild): dort schwebt ein „!“, bis der erste Schritt gelöst ist.
@export var start_marker: NodePath

var _levels: Dictionary = {}
var _mark: Label3D


func _ready() -> void:
	add_to_group(&"puzzle_chain")
	var at: Node3D = get_node_or_null(start_marker) as Node3D
	if at == null and not steps.is_empty():
		at = get_node_or_null(steps[0]) as Node3D
	if at:
		_mark = Label3D.new()
		_mark.text = "!"
		_mark.font_size = 160
		_mark.outline_size = 36
		_mark.modulate = Color(1, 0.72, 0.2)
		_mark.billboard = BaseMaterial3D.BILLBOARD_ENABLED
		_mark.position = Vector3.UP * 3.4
		at.add_child.call_deferred(_mark)


func _process(_delta: float) -> void:
	if _mark == null:
		return
	var started: bool = next_step() != 0
	var t: Triggerable = _mark.get_parent() as Triggerable
	if started or (t and t.is_completed):
		_mark.queue_free()
		_mark = null
		return
	_mark.position.y = 3.4 + sin(Time.get_ticks_msec() * 0.004) * 0.25


func next_step() -> int:
	for i: int in steps.size():
		var t: Triggerable = get_node_or_null(steps[i]) as Triggerable
		if t and not t.is_completed:
			return i
	return -1


func is_solved() -> bool:
	return next_step() < 0


func step_position(i: int) -> Vector3:
	var t: Node3D = get_node_or_null(steps[i]) as Node3D
	return t.global_position if t else Vector3.ZERO


func give_hint() -> String:
	var i: int = next_step()
	if i < 0:
		return ""
	var lvl: int = mini(int(_levels.get(i, 0)) + 1, 3)
	_levels[i] = lvl
	var id: String = "%s%d_%d" % [hint_prefix, i + 1, lvl]
	GameState.note_hint(id)
	return id


static func nearest(tree: SceneTree, from: Vector3) -> PuzzleChain:
	var best: PuzzleChain = null
	var best_d: float = INF
	for n: Node in tree.get_nodes_in_group(&"puzzle_chain"):
		var c: PuzzleChain = n as PuzzleChain
		var i: int = c.next_step()
		if i >= 0 and c.step_position(i).distance_to(from) < best_d:
			best_d = c.step_position(i).distance_to(from)
			best = c
	return best
