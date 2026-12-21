@tool
class_name WaterVolume
extends Area3D
## Wasserbecken: der Knoten liegt in der Mitte der Wasseroberfläche, das Volumen reicht "size.y" nach unten.
## Rusty schwimmt, sobald er tief genug drin ist; ist die Kamera unter der Oberfläche, färbt sich das Bild.

@export var size: Vector3 = Vector3(10, 4, 10):
	set(v):
		size = v
		_apply_size()

var _player: Player
var _cam_under: bool = false


func _ready() -> void:
	_apply_size()
	if Engine.is_editor_hint():
		return
	add_to_group(&"water")
	collision_layer = 0
	collision_mask = 2
	monitorable = false
	body_entered.connect(_on_body_entered)
	body_exited.connect(_on_body_exited)


func surface_y() -> float:
	return global_position.y


func _apply_size() -> void:
	var cs: CollisionShape3D = get_node_or_null(^"CollisionShape3D") as CollisionShape3D
	if cs and cs.shape is BoxShape3D:
		(cs.shape as BoxShape3D).size = size
		cs.position = Vector3(0, -size.y * 0.5, 0)
	var surf: MeshInstance3D = get_node_or_null(^"Surface") as MeshInstance3D
	if surf and surf.mesh is PlaneMesh:
		(surf.mesh as PlaneMesh).size = Vector2(size.x, size.z)


func _on_body_entered(body: Node3D) -> void:
	if body is Player:
		_player = body as Player
		_player.swim.water = self


func _on_body_exited(body: Node3D) -> void:
	if body == _player:
		if _player.swim.water == self:
			_player.swim.water = null
		_player = null


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint():
		return
	if _player and not _player.swim.in_water_state() and _player.swim.depth() > _player.movement.swim_depth \
			and _player.state_machine.state_name() != &"Hurt":
		_player.state_machine.transition_to(&"Swim")
	_update_camera()


func _update_camera() -> void:
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam == null:
		return
	var local: Vector3 = to_local(cam.global_position)
	var under: bool = local.y < 0.0 and local.y > -size.y and absf(local.x) < size.x * 0.5 and absf(local.z) < size.z * 0.5
	if under != _cam_under:
		_cam_under = under
		EventBus.camera_underwater.emit(under)
