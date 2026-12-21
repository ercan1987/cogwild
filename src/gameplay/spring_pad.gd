class_name SpringPad
extends Area3D
## Spring-Pad: auf der Platte stehen und springen = Riesensprung (Standard 9 m hoch).

@export var launch_height: float = 9.0

@onready var _top: Node3D = $Model/top


func _ready() -> void:
	collision_layer = 0
	collision_mask = 2
	monitorable = false


func _physics_process(_delta: float) -> void:
	for b: Node3D in get_overlapping_bodies():
		var p: Player = b as Player
		if p == null or p.input_locked or not Input.is_action_just_pressed(&"jump"):
			continue
		var g: float = p.movement.gravity_up()
		p.state_machine.transition_to(&"Air", {"launch": sqrt(2.0 * g * launch_height)})
		_bounce()


func _bounce() -> void:
	var t: Tween = create_tween()
	t.tween_property(_top, "position:y", -0.3, 0.06)
	t.tween_property(_top, "position:y", 0.0, 0.4).set_trans(Tween.TRANS_ELASTIC)
