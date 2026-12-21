class_name EnemyBase
extends CharacterBody3D
## Basis aller Gegner: Trefferpunkte, Rückstoß, Niederlage mit "Plopp", Berührungsschaden.
## Unterklassen implementieren _behave(delta) für ihre Bewegung.

signal defeated(enemy: EnemyBase)

@export var hp: int = 1
@export var hit_radius: float = 0.7
@export var touch_damage: int = 1
@export var gravity: float = 30.0
@export var accepts: PackedStringArray = []   ## leer = jeder Angriff wirkt

const ATTACK_STATES: Array[StringName] = [&"Roll", &"ClawAttack", &"GroundPound", &"RamFist", &"AirPeck", &"Torpedo"]

@onready var visual: Node3D = $Visual
@onready var hurtbox: Area3D = $Hurtbox

var is_defeated: bool = false
var stun_t: float = 0.0
var home: Vector3


func _ready() -> void:
	add_to_group(&"hittable")
	add_to_group(&"enemy")
	home = global_position
	collision_layer = 4
	collision_mask = 1
	hurtbox.collision_layer = 0
	hurtbox.collision_mask = 2


func _physics_process(delta: float) -> void:
	if is_defeated:
		return
	stun_t -= delta
	if stun_t <= 0.0:
		_behave(delta)
	else:
		velocity.x = move_toward(velocity.x, 0.0, 10.0 * delta)
		velocity.z = move_toward(velocity.z, 0.0, 10.0 * delta)
		if gravity > 0.0:
			velocity.y -= gravity * delta
		move_and_slide()
	_touch_player()


## Für Unterklassen: eigene Bewegung (inkl. move_and_slide).
func _behave(_delta: float) -> void:
	pass


func player() -> Player:
	return get_tree().get_first_node_in_group(&"player") as Player


func face(dir: Vector3, delta: float, rate: float = 6.0) -> void:
	if Vector2(dir.x, dir.z).length() > 0.05:
		visual.rotation.y = lerp_angle(visual.rotation.y, atan2(-dir.x, -dir.z), 1.0 - exp(-rate * delta))


func hit_position() -> Vector3:
	return global_position + Vector3.UP * 0.4


func on_hit(by: Node) -> void:
	if is_defeated or stun_t > 0.25:
		return
	if not accepts.is_empty() and not String(PlayerCombat.attack_kind(by)) in accepts:
		return
	hp -= 1
	var away: Vector3 = global_position - (by as Node3D).global_position
	away.y = 0.0
	velocity = away.normalized() * 7.0 + Vector3.UP * 5.0
	stun_t = 0.6
	visual.scale = Vector3(1.4, 0.6, 1.4)
	create_tween().tween_property(visual, "scale", Vector3.ONE, 0.3).set_trans(Tween.TRANS_ELASTIC)
	if hp <= 0:
		_defeat()


func on_pound(by: Node) -> void:
	on_hit(by)


func _defeat() -> void:
	is_defeated = true
	remove_from_group(&"hittable")
	remove_from_group(&"enemy")
	collision_layer = 0
	defeated.emit(self)
	var t: Tween = create_tween().set_parallel()
	t.tween_property(visual, "position:y", 2.5, 0.6).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	t.tween_property(visual, "rotation:z", TAU * 2.0, 0.6)
	t.chain().tween_property(visual, "scale", Vector3.ZERO, 0.2)
	t.chain().tween_callback(queue_free)


func _touch_player() -> void:
	if touch_damage <= 0 or stun_t > 0.0:
		return
	for b: Node3D in hurtbox.get_overlapping_bodies():
		var p: Player = b as Player
		if p and not p.state_machine.state_name() in ATTACK_STATES:
			p.damage.take_hit(touch_damage, global_position)
