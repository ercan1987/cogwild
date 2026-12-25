class_name WaterFx
extends Node3D
## Wasser rund um die Figur. Eintauchen: Krone, Fontäne, Tropfenkranz, Gischtwolke, Schaumteppich, Nachspritzer und Ringe.
## Schwimmen und Waten: Gischt hinter der Figur, Schaumspur, Krone und Spritzer je Zug. Auftauchen: Tropfen.
## PlayerFx legt diesen Knoten an; der Stampfer im flachen Wasser löst einen vollen Platscher aus.

const FOAM_SHADER: Shader = preload("res://assets/shaders/foam_patch.gdshader")

@export var ring_shader: Shader
@export var water_color: Color = Color(1.0, 1.0, 1.0, 1.0)
@export var mist_color: Color = Color(1.0, 1.0, 1.0, 0.55)
## Abstand der Ringe (s) und bis zu welcher Tiefe unter der Oberfläche Ringe, Gischt und Schaum entstehen (m).
@export var wake_interval: float = 0.22
@export var wake_depth: float = 1.7
## Abstand der Spritzer je Schwimmzug oder Schritt (s), ab welchem Tempo sie kommen (m/s), Abstand der Schaumflecken (s).
@export var stroke_interval: float = 0.42
@export var stroke_speed: float = 1.8
@export var foam_interval: float = 0.26
## Kleinste Wucht eines Platschers (0..1): Auch wer nur ins Wasser läuft, spritzt sichtbar.
@export_range(0.0, 1.0) var least_splash: float = 0.5

var player: Player
var _jet: CPUParticles3D
var _burst: CPUParticles3D
var _mist: CPUParticles3D
var _rebound: CPUParticles3D
var _kick: CPUParticles3D
var _wake: CPUParticles3D
var _drip: CPUParticles3D
var _crowns: Array[SplashCrown] = []
var _rings: Array[MeshInstance3D] = []
var _foams: Array[MeshInstance3D] = []
var _turn: int = 0
var _was_wet: bool = false
var _was_under: bool = false
var _wake_t: float = 0.0
var _stroke_t: float = 0.0
var _foam_t: float = 0.0


func _ready() -> void:
	var drop: StandardMaterial3D = FxKit.blob_material()
	_jet = _drops(drop, 40, 0.95, Vector2(5.0, 10.0), 15.0, 0.0, 18.0, Vector2(0.2, 0.5))
	_burst = _drops(drop, 46, 0.7, Vector2(3.0, 6.5), 68.0, 0.5, 13.0, Vector2(0.16, 0.42))
	_rebound = _drops(drop, 20, 0.7, Vector2(3.5, 7.0), 9.0, 0.0, 15.0, Vector2(0.16, 0.36))
	_kick = _drops(drop, 16, 0.5, Vector2(2.2, 4.8), 40.0, 0.0, 13.0, Vector2(0.14, 0.34))
	_drip = _drops(drop, 26, 0.55, Vector2(1.0, 3.0), 46.0, 0.0, 12.0, Vector2(0.1, 0.22))
	_wake = _drops(drop, 32, 0.5, Vector2(1.4, 3.4), 52.0, 0.25, 10.0, Vector2(0.12, 0.3), true)
	_wake.emitting = false
	_mist = FxKit.particles(self, FxKit.dot_material(), 14, 0.7, Vector2(0.6, 2.0), 180.0, 0.9, 0.0, Vector2(0.8, 1.6), mist_color)
	for i: int in 3:
		_crowns.append(SplashCrown.make(self, water_color))
	for i: int in 8:
		_rings.append(FxKit.ring(self, ring_shader, water_color))
		_foams.append(FxKit.ring(self, FOAM_SHADER, water_color))
	EventBus.player_pounded.connect(_on_pounded)


func _drops(m: Material, amount: int, life: float, speed: Vector2, spread: float, flat: float, fall: float, size: Vector2, stream: bool = false) -> CPUParticles3D:
	var p: CPUParticles3D = FxKit.particles(self, m, amount, life, speed, spread, flat, fall, size, water_color, stream)
	FxKit.hold(p, water_color)
	return p


func _physics_process(delta: float) -> void:
	if not is_instance_valid(player):
		set_physics_process(false)
		return
	var water: WaterVolume = player.swim.water
	var here: Vector3 = player.global_position
	var streaming: bool = false
	if water:
		var top: Vector3 = Vector3(here.x, water.surface_y() + 0.04, here.z)
		var under: bool = top.y - here.y > wake_depth
		if not _was_wet:
			plunge(top, clampf(-player.velocity.y / 12.0, least_splash, 1.0))
		elif under != _was_under:                      # ab- oder auftauchen
			plunge(top, least_splash)
		_was_under = under
		if not under:
			streaming = _trail(top, delta)
	elif _was_wet:
		FxKit.fire(_drip, here + Vector3.UP * 0.6)
	_wake.emitting = streaming
	_was_wet = water != null


## Spur beim Schwimmen und Waten; meldet, ob die Gischt hinter der Figur laufen soll.
func _trail(top: Vector3, delta: float) -> bool:
	var speed: float = player.motor.horizontal_velocity().length()
	var back: Vector3 = -player.motor.forward()
	_wake_t -= delta
	_stroke_t -= delta
	_foam_t -= delta
	_wake.global_position = top + back * 0.35
	_wake.direction = (Vector3.UP + back * 0.8).normalized()
	if _wake_t <= 0.0:
		_wake_t = wake_interval if speed > 1.0 else 1.0
		_ring(top, 0.7 if speed > 1.0 else 0.5, 2.6 if speed > 1.0 else 1.5, 0.9)
	if speed > 1.0 and _foam_t <= 0.0:
		_foam_t = foam_interval
		_foam(top + back * 0.5, 0.5, 1.1, 1.2)
	if speed > stroke_speed and _stroke_t <= 0.0:
		_stroke_t = stroke_interval
		FxKit.fire(_kick, top + back * 0.5)
		_crown(top - back * 0.25, 0.95, 0.5, 0.36)
	return speed > 0.8


## Eintauchen: je härter der Aufprall (force 0..1), desto höher und breiter.
func plunge(at: Vector3, force: float) -> void:
	_jet.initial_velocity_max = lerpf(5.5, 11.5, force)
	_jet.scale_amount_max = lerpf(0.34, 0.6, force)
	_burst.initial_velocity_max = lerpf(3.5, 7.5, force)
	_rebound.initial_velocity_max = lerpf(4.0, 8.5, force)
	for p: CPUParticles3D in [_jet, _burst, _mist]:
		FxKit.fire(p, at)
	get_tree().create_timer(0.16).timeout.connect(FxKit.fire.bind(_rebound, at))
	_crown(at, lerpf(1.5, 3.0, force), lerpf(0.9, 1.9, force), 0.55)
	_foam(at, 0.7, lerpf(1.5, 2.6, force), 1.5)
	_ring(at, 0.6, 2.4 + 3.4 * force, 1.0)
	_ring(at, 0.4, 1.6 + 2.4 * force, 1.2, 0.15)
	_ring(at, 0.3, 1.0 + 1.5 * force, 1.3, 0.32)
	if force > 0.6:
		EventBus.camera_shake.emit(0.22)


func _crown(at: Vector3, width: float, height: float, seconds: float) -> void:
	_turn += 1
	_crowns[_turn % _crowns.size()].burst(at, width, height, seconds)


func _ring(at: Vector3, from: float, to: float, seconds: float, delay: float = 0.0) -> void:
	_turn += 1
	FxKit.spread_ring(_rings[_turn % _rings.size()], at, from, to, seconds, delay)


func _foam(at: Vector3, from: float, to: float, seconds: float) -> void:
	_turn += 1
	FxKit.spread_ring(_foams[_turn % _foams.size()], at - Vector3.UP * 0.015, from, to, seconds)


func _on_pounded(where: Vector3, _normal: Vector3) -> void:
	if is_instance_valid(player) and player.swim.water:
		plunge(Vector3(where.x, player.swim.water.surface_y() + 0.04, where.z), 1.0)
