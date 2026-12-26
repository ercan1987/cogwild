class_name PcLight
extends OmniLight3D
## Zusatzlicht nur für die PC-Fassung (Forward+), z. B. eine Laterne in einer Höhle. Browser und Handy rechnen allein die Sonne
## (Budget: ein Licht) – dort entfernt sich der Knoten beim Start selbst.


func _ready() -> void:
	if RenderingServer.get_current_rendering_method() != "forward_plus":
		queue_free()
