class_name PlayerFx
extends Node3D
## Effekte rund um die Figur: Platschen, Gischt und Ringe beim Eintauchen, Bugwelle beim Schwimmen und Waten, Tropfen beim
## Auftauchen, Staub beim Abspringen und Landen, Kamerawackeln bei harter Landung.

@export var player_path: NodePath
@export var ring_shader: Shader
@export var water_color: Color = Color(0.93, 0.98, 1.0, 0.95)
@export var dust_color: Color = Color(1.0, 0.93, 0.74, 0.75)
## Ab dieser Fallhöhe (m) wackelt die Kamera beim Landen.
@export var hard_landing: float = 3.5
## Abstand der Ringe beim Schwimmen (s) und bis zu welcher Tiefe unter der Oberfläche sie entstehen (m).
@export var wake_interval: float = 0.3
@export var wake_depth: float = 1.7

var _player: Player
var _splash: CPUParticles3D
var _spray: CPUParticles3D
var _drip: CPUParticles3D
var _dust: CPUParticles3D
var _puff: CPUParticles3D
var _rings: Array[MeshInstance3D] = []
var _next_ring: int = 0
var _was_wet: bool = false
var _was_floor: bool = true
var _wake_t: float = 0.0


func _ready() -> void:
	_player = get_node_or_null(player_path) as Player
	if _player == null:
		set_physics_process(false)
		return
	var dot: StandardMaterial3D = FxKit.dot_material()
	_splash = FxKit.particles(self, dot, 28, 0.8, Vector2(3.0, 7.0), 32.0, 0.0, 15.0, Vector2(0.14, 0.34), water_color)
	_spray = FxKit.particles(self, dot, 16, 0.55, Vector2(1.6, 3.2), 180.0, 0.9, 2.5, Vector2(0.35, 0.7), water_color)
	_drip = FxKit.particles(self, dot, 9, 0.5, Vector2(1.0, 2.6), 40.0, 0.0, 12.0, Vector2(0.08, 0.18), water_color)
	_dust = FxKit.particles(self, dot, 14, 0.55, Vector2(1.2, 2.8), 180.0, 0.92, -0.6, Vector2(0.35, 0.75), dust_color)
	_puff = FxKit.particles(self, dot, 7, 0.4, Vector2(0.6, 1.5), 180.0, 0.85, -0.4, Vector2(0.25, 0.45), dust_color)
	for i: int in 5:
		_rings.append(FxKit.ring(self, ring_shader, water_color))
	EventBus.player_landed.connect(_on_landed)


func _physics_process(delta: float) -> void:
	if not is_instance_valid(_player):
		set_physics_process(false)
		return
	var water: WaterVolume = _player.swim.water
	var wet: bool = water != null
	var here: Vector3 = _player.global_position
	if wet:
		var top: Vector3 = Vector3(here.x, water.surface_y() + 0.04, here.z)
		if not _was_wet:
			_plunge(top, clampf(-_player.velocity.y / 12.0, 0.3, 1.0))
		_wake_t -= delta
		if _wake_t <= 0.0 and _player.motor.horizontal_velocity().length() > 1.0 and top.y - here.y < wake_depth:
			_wake_t = wake_interval
			_ring(top, 0.7, 2.2, 0.9)
	elif _was_wet:
		FxKit.fire(_drip, here + Vector3.UP * 0.6)
	var on_floor: bool = _player.is_on_floor()
	if _was_floor and not on_floor and _player.velocity.y > 2.0 and not wet:
		FxKit.fire(_puff, here + Vector3.UP * 0.05)
	_was_wet = wet
	_was_floor = on_floor


## Eintauchen: Tropfen nach oben, Gischt flach zur Seite, zwei Ringe; je härter der Aufprall, desto größer.
func _plunge(at: Vector3, force: float) -> void:
	_splash.initial_velocity_max = lerpf(3.5, 8.5, force)
	_splash.scale_amount_max = lerpf(0.22, 0.42, force)
	FxKit.fire(_splash, at)
	FxKit.fire(_spray, at)
	_ring(at, 0.6, 1.8 + 2.6 * force, 0.9)
	_ring(at, 0.4, 1.2 + 1.8 * force, 1.1, 0.18)
	if force > 0.7:
		EventBus.camera_shake.emit(0.15)


func _ring(at: Vector3, from: float, to: float, seconds: float, delay: float = 0.0) -> void:
	FxKit.spread_ring(_rings[_next_ring], at, from, to, seconds, delay)
	_next_ring = (_next_ring + 1) % _rings.size()


func _on_landed(jump_height: float) -> void:
	if not is_instance_valid(_player) or _player.swim.water != null:
		return
	FxKit.fire(_dust, _player.global_position + Vector3.UP * 0.05)
	if jump_height > hard_landing:
		EventBus.camera_shake.emit(0.2)
