@tool
class_name Climbable
extends Area3D
## Etwas zum Hochklettern: Palme oder Stange (POLE, Rusty kann drumherum klettern) bzw. Ranken-Wand
## (WALL, Rusty klettert auf der Vorderseite (-Z) hoch, runter und seitwärts). Der Knoten liegt unten in der Mitte.
## Oben angekommen klettert Rusty über die Kante, wenn "top_exit" an ist.

enum Mode { POLE, WALL }

@export var mode: Mode = Mode.POLE
@export var height: float = 6.0:
	set(v):
		height = v
		_apply_shape()
@export var radius: float = 0.35:  ## Stammradius bzw. halbe Wanddicke
	set(v):
		radius = v
		_apply_shape()
@export var width: float = 3.0:    ## nur WALL
	set(v):
		width = v
		_apply_shape()
@export var top_exit: bool = true
## false: aus der Luft nur festhalten, wenn Rusty aktiv hindrückt (z. B. Ranken in einem Schacht, durch den man fallen soll)
@export var air_grab: bool = true

var _blocked_until: int = 0


func _ready() -> void:
	_apply_shape()
	if Engine.is_editor_hint():
		return
	add_to_group(&"climbable")
	collision_layer = 0
	collision_mask = 2
	monitorable = false


## Kurz nach dem Absprung nicht sofort wieder festhalten.
func block_regrab(seconds: float) -> void:
	_blocked_until = Time.get_ticks_msec() + int(seconds * 1000.0)


func _physics_process(_delta: float) -> void:
	if Engine.is_editor_hint() or not monitoring or Time.get_ticks_msec() < _blocked_until:
		return
	for b: Node3D in get_overlapping_bodies():
		var p: Player = b as Player
		if p == null or p.input_locked or not _near(p.global_position):
			continue
		var st: StringName = p.state_machine.state_name()
		var to: Vector3 = (global_position - p.global_position) * Vector3(1, 0, 1)
		var pushing: bool = p.move_input.dot(to.normalized()) > 0.5 if mode == Mode.POLE else p.move_input.dot(-global_basis.z) < -0.5
		if (st in [&"Air", &"Flutter"] and (air_grab or pushing)) or (st in [&"Idle", &"Move"] and pushing):
			p.state_machine.transition_to(&"Climb", {"climbable": self})


## Überlappungen können nach einem Teleport einen Frame veraltet sein: Position selbst prüfen.
func _near(pos: Vector3) -> bool:
	var l: Vector3 = to_local(pos)
	if l.y < -1.0 or l.y > height:
		return false
	if mode == Mode.POLE:
		return Vector2(l.x, l.z).length() < radius + 1.2
	return absf(l.x) < width * 0.5 + 0.4 and absf(l.z + 0.3) < radius + 1.0


func _apply_shape() -> void:
	var cs: CollisionShape3D = get_node_or_null(^"CollisionShape3D") as CollisionShape3D
	if cs == null:
		return
	if mode == Mode.POLE:
		var cyl: CylinderShape3D = cs.shape as CylinderShape3D if cs.shape is CylinderShape3D else CylinderShape3D.new()
		cyl.radius = radius + 0.6
		cyl.height = height
		cs.shape = cyl
		cs.position = Vector3(0, height * 0.5, 0)
	else:
		var box: BoxShape3D = cs.shape as BoxShape3D if cs.shape is BoxShape3D else BoxShape3D.new()
		box.size = Vector3(width, height, radius * 2.0 + 1.2)
		cs.shape = box
		cs.position = Vector3(0, height * 0.5, -0.3)
