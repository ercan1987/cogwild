class_name PlayerLean
extends Node
## Körperneigung aus der Bewegung: Die Figur legt sich beim Antreten nach vorn, beim Bremsen zurück und in Kurven nach innen.
## Gedreht wird das Modell um seine Füße (nicht um die Körpermitte), damit die Füße am Boden bleiben.

@export var model: NodePath = ^"../Visual/Body/Model"
@export var pitch_per_accel: float = 0.55    ## Grad Vor-/Rücklage je m/s² Beschleunigung in Blickrichtung
@export var roll_per_turn: float = 0.42      ## Grad Schräglage je (rad/s Drehung × m/s Tempo)
@export var max_pitch_deg: float = 8.0
@export var max_roll_deg: float = 15.0
@export var follow: float = 9.0              ## wie schnell die Neigung der Bewegung folgt

@onready var _player: Player = owner as Player
@onready var _model: Node3D = get_node(model) as Node3D

var _velocity_before: Vector3 = Vector3.ZERO
var _facing_before: float = 0.0
var _lean: Vector2 = Vector2.ZERO   # x = Vorlage (Grad, + = nach vorn), y = Schräglage (+ = nach links)


func _process(delta: float) -> void:
	if _player == null or _model == null or delta <= 0.0:
		return
	var velocity: Vector3 = _player.motor.horizontal_velocity()
	var accel: float = (velocity - _velocity_before).dot(_player.motor.forward()) / delta
	var turn: float = angle_difference(_facing_before, _player.facing) / delta
	_velocity_before = velocity
	_facing_before = _player.facing
	var want: Vector2 = Vector2.ZERO
	if _player.is_on_floor() and _player.body.rotation.is_zero_approx():   # nur am Boden und nicht während Salto, Rolle oder Hieb
		want.x = clampf(accel * pitch_per_accel, -max_pitch_deg, max_pitch_deg)
		want.y = clampf(turn * velocity.length() * roll_per_turn, -max_roll_deg, max_roll_deg)
	_lean = _lean.lerp(want, 1.0 - exp(-delta * follow))
	_model.rotation = Vector3(deg_to_rad(-_lean.x), 0.0, deg_to_rad(_lean.y))
