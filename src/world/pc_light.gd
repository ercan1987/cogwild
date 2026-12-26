class_name PcLight
extends OmniLight3D
## Zusatzlicht, z. B. eine Laterne in einer Höhle. In der sparsamen Stufe rechnet allein die Sonne (Budget: ein Licht) – dort
## entfernt sich der Knoten beim Start selbst (GraphicsPreset.lights).


func _ready() -> void:
	if not Graphics.preset.lights:
		queue_free()
