class_name AirBubbles
extends Area3D
## Luftblasen-Säule: wer hindurchtaucht, bekommt den vollen Luftvorrat zurück.


func _ready() -> void:
	collision_layer = 0
	collision_mask = 2
	monitorable = false
	body_entered.connect(_on_body_entered)


func _on_body_entered(body: Node3D) -> void:
	if body is Player:
		(body as Player).swim.refill()
		(body as Player).anim.squash(Vector3(1.15, 0.9, 1.15))


func _physics_process(_delta: float) -> void:
	for b: Node3D in get_overlapping_bodies():
		if b is Player:
			(b as Player).swim.refill()
