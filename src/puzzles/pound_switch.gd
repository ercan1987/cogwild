class_name PoundSwitch
extends Triggerable
## Bodenschalter: wird mit dem Bohrer-Stampfer ausgelöst und bleibt unten.

@export var press_depth: float = 0.22
@export var pressed_color: Color = Color(0.4, 0.9, 0.35)

@onready var _button: MeshInstance3D = $Button


func _ready() -> void:
	add_to_group("poundable")


func on_pound(_by: Node) -> void:
	complete()


func _on_completed() -> void:
	var t: Tween = create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT)
	t.tween_property(_button, "position:y", _button.position.y - press_depth, 0.18)
	var m: ShaderMaterial = (_button.material_override as ShaderMaterial).duplicate() as ShaderMaterial
	m.set_shader_parameter(&"tint", pressed_color)
	_button.material_override = m
