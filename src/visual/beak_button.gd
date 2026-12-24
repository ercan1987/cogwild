class_name BeakButton
extends Button
## Knopf auf der Figurenbühne: zeigt, dass Odettes Schnabel oder Marlos Mund arbeitet. Der Reihe nach: plappern, weit öffnen, schließen.

@export var bird: NodePath
## Eigenschaft der Figur, die der Knopf bewegt (0 = zu, 1 = weit offen): bei Odette „beak_open“, bei Marlo „mouth_open“.
@export var property: String = "beak_open"
## Beschriftung = was der nächste Druck tut. Einzelne Texte, weil der Export Textlisten in abgeleiteten Szenen verliert.
@export var text_talk: String = ""
@export var text_open: String = ""
@export var text_close: String = ""
## Öffnungen einer Plapperfolge (0 = zu, 1 = weit offen), der Reihe nach angefahren.
@export var syllables: PackedFloat32Array = PackedFloat32Array([0.85, 0.2, 0.55, 0.1, 1.0, 0.35, 0.7, 0.0])
@export var syllable_time: float = 0.13
@export var open_time: float = 0.3

var _step: int = 0
var _move: Tween


func _ready() -> void:
	pressed.connect(_next)
	_label()


func _next() -> void:
	var b: Node = get_node(bird)
	if _move:
		_move.kill()
	_move = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	if _step == 0:
		for open: float in syllables:
			_move.tween_property(b, NodePath(property), open, syllable_time)
	else:
		_move.tween_property(b, NodePath(property), 1.0 if _step == 1 else 0.0, open_time)
	_step = (_step + 1) % 3
	_label()


func _label() -> void:
	var labels: Array[String] = [text_talk, text_open, text_close]
	text = labels[_step]
