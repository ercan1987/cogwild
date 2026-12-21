class_name HudBanner
extends Label
## Große Einblendung in der Bildmitte (neue Fähigkeit, Minispiel-Start, Hinweise) plus Minispiel-Uhr.
## Texte kommen als IDs aus data/dialogues.csv.

@export var show_time: float = 3.0

@onready var _timer: Label = $Timer

var _t: float = 0.0


func _ready() -> void:
	self_modulate.a = 0.0
	_timer.visible = false
	EventBus.hud_message.connect(show_text)
	EventBus.ability_unlocked.connect(func(a: StringName) -> void: show_text("ability_%s" % a))
	EventBus.minigame_timer.connect(_on_timer)


func show_text(text_id: String) -> void:
	text = DialogueDB.line(text_id).text
	_t = show_time
	scale = Vector2(1.3, 1.3)
	create_tween().tween_property(self, "scale", Vector2.ONE, 0.3).set_trans(Tween.TRANS_BACK)


func _on_timer(seconds_left: float, shown: bool) -> void:
	_timer.visible = shown
	_timer.text = "%d" % ceili(seconds_left)
	_timer.modulate = Color(1, 0.4, 0.35) if seconds_left < 6.0 else Color.WHITE


func _process(delta: float) -> void:
	_t -= delta
	self_modulate.a = move_toward(self_modulate.a, 1.0 if _t > 0.0 else 0.0, delta * 3.0)
