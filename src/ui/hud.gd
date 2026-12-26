class_name Hud
extends CanvasLayer
## Banjo-artiges HUD: erscheint nur, wenn sich etwas ändert, und verschwindet nach ein paar Sekunden.
## Tab (bzw. Steuerkreuz hoch) zeigt alles. Wenig Leben (≤ 2 Segmente) bleibt dauerhaft sichtbar.

const KINDS: Array[StringName] = [&"gear", &"screw", &"wichtel", &"robot", &"oil_can", &"clock_key"]

@export var show_time: float = 3.0
@export var font: Font

@onready var _health: HudHealth = $Health
@onready var _counters: VBoxContainer = $Counters

var _rows: Dictionary = {}       # kind -> HBoxContainer
var _labels: Dictionary = {}     # kind -> Label
var _row_t: Dictionary = {}      # kind -> verbleibende Anzeigezeit
var _health_t: float = 0.0


func _ready() -> void:
	for k: StringName in KINDS:
		_build_row(k)
	_health.modulate.a = 0.0
	EventBus.collectible_count_changed.connect(_on_count)
	EventBus.health_changed.connect(_on_health)
	EventBus.gear_celebration_started.connect(func(_g: Node3D) -> void: _show_row(&"gear", show_time + 2.0))
	_on_health(GameState.health, GameState.max_health)
	_health_t = 0.0
	add_child(PipCallout.new())


func _build_row(k: StringName) -> void:
	var row: HBoxContainer = HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_END
	row.add_theme_constant_override(&"separation", 10)
	var label: Label = Label.new()
	label.add_theme_font_override(&"font", font)
	label.add_theme_font_size_override(&"font_size", 38)
	label.add_theme_color_override(&"font_outline_color", Color(0.1, 0.06, 0.12))
	label.add_theme_constant_override(&"outline_size", 12)
	var icon: HudIcon = HudIcon.new()
	icon.kind = k
	icon.custom_minimum_size = Vector2(48, 48)
	row.add_child(label)
	row.add_child(icon)
	row.modulate.a = 0.0
	_counters.add_child(row)
	_rows[k] = row
	_labels[k] = label
	_row_t[k] = 0.0
	_set_text(k, 0, 0)


func _set_text(k: StringName, count: int, total: int) -> void:
	(_labels[k] as Label).text = "%d / %d" % [count, total] if total > 0 else str(count)


func _on_count(kind: StringName, count: int, total: int) -> void:
	if not _rows.has(kind):
		return
	_set_text(kind, count, total)
	if count > 0:
		_show_row(kind, show_time)


func _show_row(kind: StringName, t: float) -> void:
	_row_t[kind] = t
	var row: Control = _rows[kind]
	row.scale = Vector2(1.15, 1.15)
	create_tween().tween_property(row, "scale", Vector2.ONE, 0.25).set_trans(Tween.TRANS_BACK)


func _on_health(current: int, maximum: int) -> void:
	if current < _health.current:
		_health.pulse = 1.0
	_health.maximum = maximum
	_health.current = current
	_health_t = show_time


func _process(delta: float) -> void:
	if Input.is_action_just_pressed(&"show_hud"):
		_health_t = show_time
		for k: StringName in KINDS:
			if GameState.total(k) > 0 or GameState.count(k) > 0:
				_row_t[k] = show_time
	_health_t -= delta
	var keep: bool = _health.current <= 2
	_health.modulate.a = move_toward(_health.modulate.a, 1.0 if _health_t > 0.0 or keep else 0.0, delta * 4.0)
	for k: StringName in KINDS:
		_row_t[k] -= delta
		var row: Control = _rows[k]
		row.modulate.a = move_toward(row.modulate.a, 1.0 if _row_t[k] > 0.0 else 0.0, delta * 4.0)
		row.visible = row.modulate.a > 0.0
