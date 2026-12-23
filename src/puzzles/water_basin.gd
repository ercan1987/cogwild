class_name WaterBasin
extends Triggerable
## Becken mit Wasserstand voll/leer (Schleusen-Rätsel). Bewegt seine Wasserfläche; leer ist der Boden begehbar.
## Meldet completed, sobald es zum ersten Mal leer ist (für Hinweise/Zähler).

signal level_changed(full: bool)

@export var water: NodePath = ^"Water"
@export var full_y: float = -0.2
@export var empty_y: float = -6.4
@export var start_full: bool = true
@export var drain_time: float = 2.5

var full: bool = true
var busy: bool = false


func _ready() -> void:
	full = start_full
	var w: Node3D = get_node_or_null(water) as Node3D
	if w:
		w.position.y = full_y if full else empty_y
		w.visible = full


## Wasser hinein (true) oder hinaus (false); Rückgabe: ob sich etwas geändert hat.
func set_full(on: bool) -> bool:
	if on == full or busy:
		return false
	full = on
	busy = true
	var w: Node3D = get_node(water) as Node3D
	w.visible = true
	var t: Tween = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	t.tween_property(w, "position:y", full_y if on else empty_y, drain_time)
	t.tween_callback(_done)
	level_changed.emit(on)
	EventBus.progress_changed.emit()
	return true


func _done() -> void:
	busy = false
	(get_node(water) as Node3D).visible = full
	if not full:
		complete()


func save_state() -> Variant:
	return full


## Speicherstand: Wasserstand sofort setzen.
func load_state(v: Variant) -> void:
	full = bool(v)
	var w: Node3D = get_node(water) as Node3D
	w.position.y = full_y if full else empty_y
	w.visible = full
