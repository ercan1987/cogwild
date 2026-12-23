class_name Breakable
extends Triggerable
## Kiste, Fass, Krug … zum Zerhauen (Krallenhieb, Rolle, Picken, Stampfer, Ramm-Faust, Torpedo, Mutter).
## Drin steckt "amount" Mal "contents" (z. B. Schrauben oder ein Honigtopf), die herausspringen.

@export var contents: PackedScene = preload("res://scenes/gameplay/collectibles/screw.tscn")
@export var amount: int = 3
@export var kind: StringName = &"screw"  ## für die Zählung in LevelInfo
@export var hit_radius: float = 0.8

@onready var _model: Node3D = $Model
@onready var _debris: CPUParticles3D = $Debris


func _ready() -> void:
	add_to_group(&"hittable")
	add_to_group(&"poundable")
	if amount > 0:
		add_to_group(&"collectible_container")


func hit_position() -> Vector3:
	return global_position + Vector3.UP * 0.5


func on_hit(_by: Node) -> void:
	complete()


func on_pound(_by: Node) -> void:
	complete()


func _on_completed() -> void:
	remove_from_group(&"hittable")
	remove_from_group(&"poundable")
	_debris.restart()
	_model.hide()
	for c: Node in get_children():
		if c is CollisionObject3D:
			(c as CollisionObject3D).collision_layer = 0
	for i in (0 if GameState.restoring else amount):  # beim Laden kein neuer Inhalt
		var item: Node3D = contents.instantiate() as Node3D
		get_parent().add_child(item)
		var a: float = TAU * i / maxf(1.0, amount) + randf() * 0.5
		var to: Vector3 = global_position + Vector3(cos(a) * 1.4, 0.9, sin(a) * 1.4)
		item.global_position = global_position + Vector3.UP * 0.6
		var t: Tween = item.create_tween()
		t.tween_property(item, "global_position", to + Vector3.UP * 1.2, 0.25).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
		t.tween_property(item, "global_position", to, 0.3).set_trans(Tween.TRANS_BOUNCE).set_ease(Tween.EASE_OUT)
