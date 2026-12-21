class_name BarrelCannon
extends Node3D
## Fass-Kanone (wie in DK64): reinspringen, das Fass dreht sich zum Ziel und schießt Rusty im Bogen dorthin.
## Ziel ist ein Knoten ("target", z. B. die nächste Kanone für Ketten) oder ein lokaler Punkt.
## "auto_fire": schießt nach "delay" Sekunden von selbst, sonst mit Springen.

@export var target: NodePath
@export var target_offset: Vector3 = Vector3(0, 6, -15)
@export var flight_time: float = 1.2
@export var auto_fire: bool = false
@export var delay: float = 0.5

const MOVEMENT: MovementConfig = preload("res://resources/movement_config.tres")

@onready var _catch: Area3D = $Catch
@onready var _barrel: Node3D = $Barrel

var _cool: float = 0.0


func _ready() -> void:
	_catch.collision_layer = 0
	_catch.collision_mask = 2
	_catch.monitorable = false


func aim_point() -> Vector3:
	var n: Node3D = get_node_or_null(target) as Node3D
	return n.global_position if n else to_global(target_offset)


## Startgeschwindigkeit für einen Bogen, der nach flight_time genau am Ziel ankommt.
func launch_velocity(g: float) -> Vector3:
	var from: Vector3 = muzzle()
	var to: Vector3 = aim_point()
	var v: Vector3 = (to - from) / flight_time
	v.y = (to.y - from.y + 0.5 * g * flight_time * flight_time) / flight_time
	return v


func muzzle() -> Vector3:
	return global_position + Vector3.UP * 1.0


func _process(delta: float) -> void:
	_cool -= delta
	# Fassöffnung (+Y) zeigt in Abschussrichtung
	var y: Vector3 = launch_velocity(MOVEMENT.gravity_up()).normalized()
	var x: Vector3 = y.cross(Vector3.FORWARD if absf(y.z) < 0.95 else Vector3.RIGHT).normalized()
	var goal: Basis = Basis(x, y, x.cross(y)).orthonormalized()
	_barrel.basis = _barrel.basis.slerp(goal, 1.0 - exp(-6.0 * delta)).orthonormalized()


func fired() -> void:
	_cool = 0.6
	var m: Node3D = _barrel.get_node(^"Model") as Node3D  # nur das Modell federt, die Ausrichtung bleibt sauber
	m.scale = Vector3(1.25, 0.8, 1.25)
	create_tween().tween_property(m, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_ELASTIC)


func _physics_process(_delta: float) -> void:
	if _cool > 0.0:
		return
	for b: Node3D in _catch.get_overlapping_bodies():
		var p: Player = b as Player
		if p and not p.state_machine.state_name() in [&"Cannon", &"Hurt"]:
			p.state_machine.transition_to(&"Cannon", {"cannon": self})
