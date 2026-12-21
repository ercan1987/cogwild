@tool
class_name CameraZone
extends Area3D
## Kamerazone: übersteuert Winkel und Abstand weich, solange der Spieler darin ist.
## Größe im Inspector über "size" einstellen.

@export var size: Vector3 = Vector3(6, 4, 6):
	set(value):
		size = value
		_apply_size()
@export var use_yaw: bool = true
@export_range(-180.0, 180.0) var yaw_deg: float = 0.0
@export_range(-10.0, 85.0) var pitch_deg: float = 30.0
@export var distance: float = 7.0


func _ready() -> void:
	_apply_size()
	if Engine.is_editor_hint():
		return
	collision_layer = 0
	collision_mask = 2
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func _apply_size() -> void:
	var cs: CollisionShape3D = get_node_or_null("CollisionShape3D") as CollisionShape3D
	if cs and cs.shape is BoxShape3D:
		(cs.shape as BoxShape3D).size = size


func _on_body_entered(body: Node3D) -> void:
	if body.is_in_group("player"):
		EventBus.camera_zone_entered.emit(self)


func _on_body_exited(body: Node3D) -> void:
	if body.is_in_group("player"):
		EventBus.camera_zone_exited.emit(self)
