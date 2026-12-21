class_name HudAir
extends Control
## Luftanzeige beim Tauchen: eine Reihe Luftblasen, die nacheinander platzen. Wird rot, wenn es knapp wird.

@export var bubbles: int = 8
@export var bubble_size: float = 30.0

var _ratio: float = 1.0
var _shown: bool = false


func _ready() -> void:
	modulate.a = 0.0
	EventBus.air_changed.connect(_on_air)


func _on_air(ratio: float, shown: bool) -> void:
	_ratio = ratio
	_shown = shown
	queue_redraw()


func _process(delta: float) -> void:
	modulate.a = move_toward(modulate.a, 1.0 if _shown else 0.0, delta * 4.0)


func _draw() -> void:
	var filled: float = _ratio * bubbles
	var low: bool = _ratio < 0.25 and fmod(Time.get_ticks_msec() / 250.0, 2.0) > 1.0
	for i in bubbles:
		var c: Vector2 = Vector2(bubble_size * 0.6 + i * bubble_size * 1.05, bubble_size * 0.6)
		var amount: float = clampf(filled - i, 0.0, 1.0)
		var col: Color = Color(1, 0.45, 0.4, 0.9) if low else Color(0.75, 0.93, 1.0, 0.9)
		if amount > 0.0:
			draw_circle(c, bubble_size * 0.45 * (0.5 + 0.5 * amount), col)
			draw_circle(c + Vector2(-bubble_size * 0.12, -bubble_size * 0.12), bubble_size * 0.1, Color(1, 1, 1, 0.9))
		draw_arc(c, bubble_size * 0.45, 0, TAU, 20, Color(0.1, 0.2, 0.35, 0.8), 2.0)
