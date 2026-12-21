class_name UnderwaterTint
extends ColorRect
## Färbt das Bild blaugrün, solange die Kamera unter Wasser ist (mit leichtem Wabern am Rand).

@export var strength: float = 0.32

var _count: int = 0  ## mehrere Wasserflächen können gleichzeitig "unter Wasser" melden


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	color = Color(0.1, 0.45, 0.6, 0.0)
	EventBus.camera_underwater.connect(_on_underwater)


func _on_underwater(active: bool) -> void:
	_count = maxi(0, _count + (1 if active else -1))
	create_tween().tween_property(self, "color:a", strength if _count > 0 else 0.0, 0.25)
