class_name BouncePad
extends Area3D
## Sprungpolster (Sprungmuschel, Sprungpilz): wer drauf landet, wird automatisch hochgeschleudert.
## Mit gehaltener Sprungtaste geht es höher. Das Oberteil ("Top") federt sichtbar ein.

@export var height: float = 0.0       ## 0 = Wert aus der MovementConfig
@export var height_held: float = 0.0
@export var top_path: NodePath = ^"Model/top"


func _ready() -> void:
	collision_layer = 0
	collision_mask = 2
	monitorable = false
	body_entered.connect(_on_body)


func _physics_process(_delta: float) -> void:
	for b: Node3D in get_overlapping_bodies():
		_on_body(b)


func _on_body(b: Node3D) -> void:
	var p: Player = b as Player
	if p == null or p.velocity.y > 0.5 or p.state_machine.state_name() in [&"Climb", &"Cannon", &"Zipline"]:
		return
	var c: MovementConfig = p.movement
	var h: float = (height_held if height_held > 0.0 else c.bounce_height_held) if p.held(&"jump") \
		else (height if height > 0.0 else c.bounce_height)
	p.state_machine.transition_to(&"Air", {"launch": sqrt(2.0 * c.gravity_up() * h)})
	p.anim.squash(Vector3(0.7, 1.4, 0.7))
	var top: Node3D = get_node_or_null(top_path) as Node3D
	if top:
		var t: Tween = create_tween()
		t.tween_property(top, "scale", Vector3(1.3, 0.5, 1.3), 0.06)
		t.tween_property(top, "scale", Vector3.ONE, 0.5).set_trans(Tween.TRANS_ELASTIC)
