class_name PipCallout
extends Label
## Zuruf unten links: „Pip: …“ – blendet ein, bleibt je nach Textlänge 3,5–7 s, blendet aus.
## Mehrere Zurufe laufen nacheinander. Hält das Spiel nicht an (anders als die Dialogbox).

@export var min_time: float = 3.5
@export var max_time: float = 7.0
@export var chars_per_second: float = 16.0

var _queue: PackedStringArray = []
var _t: float = 0.0
var _hold: bool = false   # während Dialogen wartet der Zuruf


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	anchor_left = 0.03
	anchor_right = 0.5
	anchor_top = 0.72
	anchor_bottom = 0.9
	vertical_alignment = VERTICAL_ALIGNMENT_BOTTOM
	add_theme_font_override(&"font", load("res://assets/fonts/LilitaOne-Regular.ttf") as Font)
	add_theme_font_size_override(&"font_size", 26)
	add_theme_color_override(&"font_color", Color(1, 0.95, 0.8))
	add_theme_color_override(&"font_outline_color", Color(0.1, 0.06, 0.12))
	add_theme_constant_override(&"outline_size", 10)
	modulate.a = 0.0
	EventBus.callout_requested.connect(show_line)
	EventBus.dialogue_started.connect(func(_s: Node) -> void: _hold = true)
	EventBus.dialogue_finished.connect(func(_s: Node) -> void: _hold = false)


func show_line(text_id: String) -> void:
	if GameState.restoring or text_id in _queue:
		return
	_queue.append(text_id)
	if _t <= 0.0 and not _hold:
		_next()


func is_showing() -> bool:
	return _t > 0.0


func _next() -> void:
	if _queue.is_empty():
		return
	var id: String = _queue[0]
	_queue.remove_at(0)
	var line: Dictionary = DialogueDB.line(id)
	var who: String = str(line.get("speaker", ""))
	var said: String = str(line.get("text", ""))
	text = ("%s: %s" % [who, said]) if who != "" else said
	_t = clampf(said.length() / chars_per_second, min_time, max_time)
	if who != "":
		EventBus.dialogue_line_shown.emit(who)


func _process(delta: float) -> void:
	if _hold:
		modulate.a = move_toward(modulate.a, 0.0, delta * 6.0)
		return
	if _t > 0.0:
		_t -= delta
		if _t <= 0.0:
			_next()
	elif not _queue.is_empty():
		_next()
	modulate.a = move_toward(modulate.a, 1.0 if _t > 0.25 else 0.0, delta * 4.0)
