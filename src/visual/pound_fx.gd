class_name PoundFx
extends Node3D
## Einschlag des Bohrer-Stampfers: Lichtblitz, Staubwalze nach allen Seiten, Staubsäule, fliegende Brocken, zwei Druckwellen-Ringe
## und eine rissige Einschlagstelle, die kurz stehen bleibt. Ringe und Risse liegen in der Bodenneigung. Hängt an der Figur und
## hört auf EventBus.player_pounded; im Wasser übernimmt das Platschen (WaterFx).

const RING_SHADER: Shader = preload("res://assets/shaders/shock_ring.gdshader")
const MARK_SHADER: Shader = preload("res://assets/shaders/impact_mark.gdshader")

@export var dust_color: Color = Color(0.98, 0.9, 0.72, 0.9)
@export var chunk_color: Color = Color(0.42, 0.3, 0.2, 1.0)
@export var ring_color: Color = Color(1.0, 0.98, 0.9, 0.95)
@export var mark_color: Color = Color(0.22, 0.14, 0.08, 0.62)
## Halbmesser, bis zu dem die Druckwelle läuft (etwas über die Reichweite des Stampfers hinaus), und ihre Dauer.
@export var ring_size: float = 3.1
@export var ring_time: float = 0.42
## Halbmesser der Einschlagstelle, wie lange sie stehen bleibt und wie lange sie verblasst (s).
@export var mark_size: float = 1.5
@export var mark_hold: float = 0.9
@export var mark_fade: float = 0.8

var _flash: CPUParticles3D
var _wave: CPUParticles3D
var _column: CPUParticles3D
var _chunks: CPUParticles3D
var _rings: Array[MeshInstance3D] = []
var _mark: MeshInstance3D
var _mark_tween: Tween


func _ready() -> void:
	top_level = true
	var dot: StandardMaterial3D = FxKit.dot_material()
	_flash = FxKit.particles(self, dot, 1, 0.14, Vector2.ZERO, 0.0, 0.0, 0.0, Vector2(4.2, 4.2), Color(1.0, 1.0, 0.92, 0.9))
	_wave = FxKit.particles(self, dot, 44, 0.75, Vector2(5.0, 10.5), 180.0, 0.97, -0.5, Vector2(0.7, 1.6), dust_color)
	_column = FxKit.particles(self, dot, 18, 0.7, Vector2(2.5, 6.0), 26.0, 0.0, 5.0, Vector2(0.6, 1.3), dust_color)
	_chunks = FxKit.particles(self, FxKit.blob_material(Color(0.5, 0.42, 0.36, 1.0)), 24, 0.95, Vector2(5.0, 11.0), 48.0, 0.0, 24.0, Vector2(0.12, 0.34), chunk_color)
	FxKit.hold(_chunks, chunk_color, 0.8)
	for i: int in 2:
		_rings.append(FxKit.ring(self, RING_SHADER, ring_color))
	_mark = FxKit.ring(self, MARK_SHADER, mark_color)
	EventBus.player_pounded.connect(_on_pounded)


func _on_pounded(where: Vector3, normal: Vector3) -> void:
	var player: Player = get_parent() as Player
	if player and player.swim.water != null:
		return
	var up: Vector3 = normal if normal.length() > 0.5 else Vector3.UP
	var at: Vector3 = where + up * 0.07
	var tilt: Basis = Basis(Quaternion(Vector3.UP, up))
	FxKit.fire(_flash, at + Vector3.UP * 0.5)
	for p: CPUParticles3D in [_wave, _column, _chunks]:
		p.direction = up
		FxKit.fire(p, at + up * 0.1)
	for ring: MeshInstance3D in _rings:
		ring.global_basis = tilt
	FxKit.spread_ring(_rings[0], at, 0.6, ring_size, ring_time)
	FxKit.spread_ring(_rings[1], at, 0.4, ring_size * 0.62, ring_time * 1.3, 0.08)
	_show_mark(at - up * 0.02, tilt)


func _show_mark(at: Vector3, tilt: Basis) -> void:
	var m: ShaderMaterial = _mark.material_override as ShaderMaterial
	_mark.global_basis = tilt.rotated(tilt.y, randf() * TAU)
	_mark.scale = Vector3(mark_size * 0.6, 1.0, mark_size * 0.6)
	_mark.global_position = at
	_mark.visible = true
	m.set_shader_parameter(&"fade", 1.0)
	if _mark_tween:
		_mark_tween.kill()
	_mark_tween = create_tween()
	_mark_tween.tween_property(_mark, "scale", Vector3(mark_size, 1.0, mark_size), 0.09).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_mark_tween.tween_interval(mark_hold)
	_mark_tween.tween_property(m, "shader_parameter/fade", 0.0, mark_fade)
	_mark_tween.tween_callback(_mark.set_visible.bind(false))
