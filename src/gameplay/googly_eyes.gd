@tool
class_name GooglyEyes
extends Node3D
## Rare-Kulleraugen: zwei Augäpfel mit Pupillen, blinzeln alle 2–5 s und folgen einem Ziel.
## Blickrichtung ist lokal -Z. Funktioniert auch im Editor (Vorschau), Blinzeln nur im Spiel.
## Modi: PLAYER = schaut den Spieler an (NPCs, Objekte), WANDER = schaut in Laufrichtung
## und wackelt bei schnellen Bewegungen nach (für Rusty & Pip selbst).

enum LookMode { PLAYER, WANDER }

@export var look_mode: LookMode = LookMode.PLAYER
@export var spacing: float = 0.3:
	set(v):
		spacing = v
		_layout()
@export var eye_radius: float = 0.12:
	set(v):
		eye_radius = v
		_layout()
@export_range(0.2, 0.8) var pupil_size: float = 0.5:
	set(v):
		pupil_size = v
		_layout()
@export var look_range: float = 14.0
@export var blink_min: float = 2.0
@export var blink_max: float = 5.0
@export var wobble: float = 0.6
## Ab dieser Entfernung werden die Augen nicht mehr gezeichnet (spart Draw Calls; Wahrzeichen: größer).
@export var draw_distance: float = 30.0

@onready var _eyes: Array[Node3D] = [$EyeL as Node3D, $EyeR as Node3D]

var _look: Vector2 = Vector2.ZERO       # Pupillen-Auslenkung (x, y) im Bereich -1..1
var _look_vel: Vector2 = Vector2.ZERO
var _blink_t: float = 0.0
var _blink_phase: float = -1.0
var _last_pos: Vector3
var _last_vel: Vector3 = Vector3.ZERO


func _ready() -> void:
	_layout()
	if not Engine.is_editor_hint():
		for eye: Node3D in _eyes:
			for gi: Node in [eye, eye.get_node("Pupil")]:
				(gi as GeometryInstance3D).visibility_range_end = draw_distance
	_blink_t = randf_range(blink_min, blink_max)
	_last_pos = global_position


func _layout() -> void:
	if not is_node_ready():
		return
	for i in 2:
		var eye: Node3D = _eyes[i]
		eye.position = Vector3((-0.5 + i) * spacing, 0.0, 0.0)
		eye.scale = Vector3.ONE * eye_radius / 0.5
		(eye.get_node("Pupil") as Node3D).scale = Vector3.ONE * pupil_size
	_place_pupils()


func _process(delta: float) -> void:
	if Engine.is_editor_hint() or delta <= 0.0:
		return
	_update_look(delta)
	_update_blink(delta)
	_place_pupils()


func _update_look(delta: float) -> void:
	if absf(global_basis.determinant()) < 1e-6:  # gerade auf Größe 0 geschrumpft (z. B. beim Einsammeln)
		return
	var goal: Vector2 = Vector2.ZERO
	var vel: Vector3 = (global_position - _last_pos) / delta
	_last_pos = global_position
	if look_mode == LookMode.PLAYER:
		var p: Node3D = get_tree().get_first_node_in_group("player") as Node3D
		if p and p.global_position.distance_to(global_position) < look_range:
			goal = _dir_to_look(p.global_position + Vector3.UP * 1.2 - global_position)
	elif vel.length() > 1.0:
		goal = _dir_to_look(vel) * 0.6
	# Kulleraugen-Federung: Beschleunigung schubst die Pupillen kurz weg.
	var accel: Vector3 = (vel - _last_vel) / delta
	_last_vel = vel
	var kick: Vector3 = global_basis.inverse() * accel
	_look_vel += Vector2(-kick.x, -kick.y) * wobble * 0.002
	_look_vel += (goal - _look) * 140.0 * delta
	_look_vel *= exp(-delta * 9.0)
	_look += _look_vel * delta
	_look = _look.limit_length(1.0)


func _dir_to_look(world_dir: Vector3) -> Vector2:
	var local: Vector3 = (global_basis.inverse() * world_dir).normalized()
	if local.z > 0.3:  # Ziel liegt hinter den Augen: nur seitlich schielen
		return Vector2(signf(local.x) * 0.8, 0.0)
	return Vector2(local.x, local.y) * 1.6


func _update_blink(delta: float) -> void:
	if _blink_phase < 0.0:
		_blink_t -= delta
		if _blink_t <= 0.0:
			_blink_phase = 0.0
		return
	_blink_phase += delta / 0.14
	var lid: float = 1.0 - sin(clampf(_blink_phase, 0.0, 1.0) * PI) * 0.9
	for eye: Node3D in _eyes:
		eye.scale.y = eye_radius / 0.5 * lid
	if _blink_phase >= 1.0:
		_blink_phase = -1.0
		_blink_t = randf_range(blink_min, blink_max)


## Die Pupille sitzt auf der Kugeloberfläche (Augen-Radius 0.5 in lokalen Einheiten).
func _place_pupils() -> void:
	if not is_node_ready():
		return
	var l: Vector2 = _look * 0.6
	var dir: Vector3 = Vector3(l.x, l.y, -1.0).normalized()
	for eye: Node3D in _eyes:
		var pupil: Node3D = eye.get_node("Pupil") as Node3D
		pupil.position = dir * 0.44
		var b: Basis = Basis.looking_at(dir, Vector3.UP) * Basis(Vector3.RIGHT, -PI * 0.5)
		pupil.basis = b.scaled(Vector3.ONE * pupil_size)
