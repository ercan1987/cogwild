class_name DialogueBox
extends CanvasLayer
## Dialogfenster: zeigt Zeilen aus der DialogueDB mit Schreibmaschinen-Effekt.
## Weiter mit Springen / Angriff / Interagieren; ein Druck während des Tippens zeigt die Zeile ganz.

@export var chars_per_second: float = 50.0

@onready var _panel: Control = $Panel
@onready var _speaker: Label = $Panel/Margin/VBox/Speaker
@onready var _text: Label = $Panel/Margin/VBox/Text
@onready var _more: Label = $Panel/More

var _ids: PackedStringArray = []
var _index: int = -1
var _source: Node
var _shown: float = 0.0
var _ignore_until: int = 0


func _ready() -> void:
	_panel.visible = false
	EventBus.dialogue_requested.connect(_on_requested)
	print("Dialoge geladen: %d Zeilen" % DialogueDB.count())


func is_open() -> bool:
	return _index >= 0


func _on_requested(ids: PackedStringArray, source: Node) -> void:
	if is_open() or ids.is_empty():
		return
	_ids = ids
	_source = source
	_index = 0
	_ignore_until = Engine.get_process_frames() + 2  # der auslösende Tastendruck zählt nicht
	_panel.visible = true
	EventBus.dialogue_started.emit(source)
	_show_line()


func _show_line() -> void:
	var l: Dictionary = DialogueDB.line(_ids[_index])
	_speaker.text = l.speaker
	EventBus.dialogue_line_shown.emit(str(l.speaker))
	_text.text = l.text
	_text.visible_characters = 0
	_shown = 0.0


func _process(delta: float) -> void:
	if not is_open():
		return
	var total: int = _text.get_total_character_count()
	_shown = minf(_shown + chars_per_second * delta, float(total))
	_text.visible_characters = int(_shown)
	_more.visible = _shown >= total and fmod(Time.get_ticks_msec() / 400.0, 2.0) > 0.6
	if Engine.get_process_frames() < _ignore_until or not _advance_pressed():
		return
	if _shown < total:
		_shown = total
	elif _index + 1 < _ids.size():
		_index += 1
		_show_line()
	else:
		_close()


func _advance_pressed() -> bool:
	for a: StringName in [&"jump", &"attack", &"interact"]:
		if Input.is_action_just_pressed(a):
			return true
	return false


func _close() -> void:
	_index = -1
	_panel.visible = false
	var src: Node = _source
	_source = null
	EventBus.dialogue_finished.emit(src)
