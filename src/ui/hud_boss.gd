class_name HudBoss
extends Control
## Boss-Anzeige oben in der Mitte: Name und eine Reihe Panzer-Segmente (je Treffer eins).

@onready var _name: Label = $Name

var _left: int = 0
var _total: int = 0


func _ready() -> void:
	visible = false
	EventBus.boss_health.connect(_on_boss)


func _on_boss(name_id: String, left: int, total: int, shown: bool) -> void:
	visible = shown
	_name.text = DialogueDB.line(name_id).text
	if left < _left:
		scale = Vector2(1.08, 1.08)
		create_tween().tween_property(self, "scale", Vector2.ONE, 0.3)
	_left = left
	_total = total
	queue_redraw()


func _draw() -> void:
	var w: float = 52.0
	var x0: float = size.x * 0.5 - _total * w * 0.5
	for i in _total:
		var r: Rect2 = Rect2(Vector2(x0 + i * w + 4, 44), Vector2(w - 8, 22))
		draw_rect(r, Color(0.92, 0.4, 0.2) if i < _left else Color(0.2, 0.15, 0.2, 0.8))
		draw_rect(r, Color(0.1, 0.06, 0.12), false, 3.0)
