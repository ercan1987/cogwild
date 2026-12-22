class_name PuzzleChain
extends Node
## Aufgabenkette mit Hilfe-System: Schritte (Triggerables) in Lösungsreihenfolge, je Schritt drei
## Hinweis-Stufen in data/dialogues.csv (<hint_prefix><Schritt>_1 … _3: Richtung → Werkzeug → Lösung).
## Taste H: Pip gibt für die nächstgelegene Kette den Tipp zum ersten ungelösten Schritt, bei jedem
## weiteren Druck eine Stufe deutlicher. Gefundene Tipps merkt sich das Rätselbuch (GameState.journal).

@export var steps: Array[NodePath] = []
@export var hint_prefix: String = "hint_moor_"

var _levels: Dictionary = {}


func _ready() -> void:
	add_to_group(&"puzzle_chain")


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
