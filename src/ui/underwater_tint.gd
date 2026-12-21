class_name UnderwaterTint
extends ColorRect
## Färbt das Bild blaugrün, solange die Kamera unter Wasser ist (mit leichtem Wabern am Rand).

@export var strength: float = 0.32


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	color = Color(0.1, 0.45, 0.6, 0.0)
	EventBus.camera_underwater.connect(_on_underwater)


func _on_underwater(active: bool) -> void:
	create_tween().tween_property(self, "color:a", strength if active else 0.0, 0.25)
