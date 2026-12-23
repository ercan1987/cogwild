class_name ChainGuide
extends Node
## Wegführung für eine PuzzleChain: Ist ein Schritt gelöst, zeigt die Kamera (nach dem Ergebnis) kurz das
## nächste Ziel, Pip ruft dazu einen Satz (<next_prefix><Schritt>, falls vorhanden). Über dem aktuellen
## Ziel schwebt ein leuchtendes „!“, das verschwindet, sobald Rusty nah dran ist. Wer zu lange an einem
## Schritt hängt, bekommt von Pip einen leisen Schubs (Tipp-Stufe 1). Ist die Kette gelöst, zeigt die
## Kamera "final_target" – das nächste große Ziel.

@export var chain: NodePath = ^".."
## Je Schritt der Ort, den Kamera und Markierung zeigen (leer = der Schritt selbst).
@export var look_targets: Array[NodePath] = []
@export var next_prefix: String = "weiter_moor_"
@export var final_target: NodePath
@export var final_id: String = ""
@export var show_seconds: float = 2.6
## Ist das nächste Ziel schon nah (und meist im Bild), gibt es keine Kamerafahrt – nur Markierung und Zuruf.
@export var show_min_distance: float = 18.0
## Schweigen bis zum Schubs (0 = aus) und Abstand, ab dem die Markierung ausgeht.
@export var nudge_after: float = 90.0
@export var marker_hide_radius: float = 7.0

var _chain: PuzzleChain
var _step: int = -2
var _idle: float = 0.0
var _nudged: Dictionary = {}
var _mark: Label3D
var _pending: Array = []   # [Ziel, Zuruf-ID]: Pip spricht, wenn die Kamera beim Ziel ankommt


func _ready() -> void:
	_chain = get_node_or_null(chain) as PuzzleChain
	_mark = Label3D.new()
	_mark.text = "!"
	_mark.font_size = 160
	_mark.outline_size = 36
	_mark.modulate = Color(1, 0.72, 0.2)
	_mark.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	_mark.no_depth_test = true
	_mark.visible = false
	EventBus.progress_changed.connect(_on_progress.call_deferred)
	EventBus.showcase_started.connect(func(t: Node3D) -> void:
		if not _pending.is_empty() and t == _pending[0]:
			EventBus.callout_requested.emit(_pending[1])
			_pending = [])
	_on_progress.call_deferred()


func target(i: int) -> Node3D:
	if i < 0:
		return get_node_or_null(final_target) as Node3D
	var p: NodePath = look_targets[i] if i < look_targets.size() and not look_targets[i].is_empty() else _chain.steps[i]
	return _chain.get_node_or_null(p) as Node3D


func _on_progress() -> void:
	if _chain == null:
		return
	var i: int = _chain.next_step()
	if i == _step:
		return
	var first: bool = _step == -2
	_step = i
	_idle = 0.0
	var t: Node3D = target(i)
	_move_marker(t)
	if first or GameState.restoring:
		return
	var p: Node3D = get_tree().get_first_node_in_group(&"player") as Node3D
	var id: String = final_id if i < 0 else "%s%d" % [next_prefix, i + 1]
	var say: bool = id != "" and DialogueDB.has_line(id)
	if t and p and p.global_position.distance_to(t.global_position) > show_min_distance:
		_pending = [t, id] if say else []
		EventBus.showcase_requested.emit(t, show_seconds)
	elif say:
		EventBus.callout_requested.emit(id)


func _move_marker(t: Node3D) -> void:
	if _mark.get_parent():
		_mark.get_parent().remove_child(_mark)
	if t == null:
		return
	t.add_child(_mark)
	_mark.position = Vector3.UP * 3.4


func _process(delta: float) -> void:
	var p: Player = get_tree().get_first_node_in_group(&"player") as Player
	if p == null or _mark.get_parent() == null:
		return
	var near: bool = p.global_position.distance_to(_mark.get_parent().global_position) < marker_hide_radius
	_mark.visible = not near
	_mark.position.y = 3.4 + sin(Time.get_ticks_msec() * 0.004) * 0.25
	var glow: float = 0.75 + 0.25 * sin(Time.get_ticks_msec() * 0.006)
	_mark.modulate = Color(1, 0.72 * glow + 0.2, 0.2, 1)
	_nudge(p, delta)


## Leiser Schubs: läuft nur, solange Rusty frei herumläuft (kein Dialog, keine Kamerafahrt).
func _nudge(p: Player, delta: float) -> void:
	if nudge_after <= 0.0 or _step < 0 or p.input_locked:
		return
	_idle += delta
	if _idle < nudge_after or _nudged.has(_step):
		return
	_nudged[_step] = true
	var id: String = "%s%d_1" % [_chain.hint_prefix, _step + 1]
	if DialogueDB.has_line(id):
		GameState.note_hint(id)
		EventBus.callout_requested.emit(id)
	if not GameState.journal.has("tip_tipp_taste"):
		GameState.note_hint("tip_tipp_taste")
		EventBus.callout_requested.emit("tip_tipp_taste")
