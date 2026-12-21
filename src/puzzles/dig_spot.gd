class_name DigSpot
extends Triggerable
## Buddel-Stelle (Bruno): mit der Ramm-Faust graben. Gibt es eine Belohnung ("reward"), taucht sie auf;
## sonst nur Erde. Für die Schatzkarte: nur die richtige Stelle hat "reward" gesetzt.

@export var reward: NodePath
@export var hit_radius: float = 1.0
@export var accepts: PackedStringArray = ["ram"]

@onready var _mound: Node3D = $Model
@onready var _dirt: CPUParticles3D = $Dirt


func _ready() -> void:
	add_to_group(&"hittable")
	if "pound" in accepts:  # Stampf-Stelle
		add_to_group(&"poundable")


func on_pound(_by: Node) -> void:
	if "pound" in accepts:
		complete()


func on_hit(by: Node) -> void:
	if String(PlayerCombat.attack_kind(by)) in accepts:
		complete()


func _on_completed() -> void:
	remove_from_group(&"hittable")
	remove_from_group(&"poundable")
	_dirt.restart()
	create_tween().tween_property(_mound, "scale", Vector3(1.3, 0.15, 1.3), 0.25)
	var r: Node = get_node_or_null(reward)
	if r and r.has_method(&"trigger"):
		r.call(&"trigger")
	else:
		EventBus.hud_message.emit("dig_nothing")
