class_name FlightFx
extends Node3D
## Effekte zum Flug: Beim Zupacken stieben Federn, jeder Abschlag drückt einen Windstoß nach unten; dicht über dem Boden wirbelt
## er Staub auf. Hört auf EventBus.flight_flap.

@export var feather_a: Color = Color(0.13, 0.62, 0.68, 1.0)
@export var feather_b: Color = Color(0.96, 0.52, 0.56, 1.0)
@export var dust_color: Color = Color(1.0, 0.93, 0.74, 0.7)
## So hoch über Marlos Füßen schlagen Odettes Flügel.
@export var wing_height: float = 2.6
## Bis zu dieser Höhe über dem Boden wirbelt der Abschlag Staub auf.
@export var dust_below: float = 4.5

var _feathers_a: CPUParticles3D
var _feathers_b: CPUParticles3D
var _gust: CPUParticles3D
var _dust: CPUParticles3D


func _ready() -> void:
	var dot: StandardMaterial3D = FxKit.dot_material()
	_feathers_a = FxKit.particles(self, FxKit.blob_material(feather_a.darkened(0.3)), 9, 1.3, Vector2(1.4, 3.6), 80.0, 0.0, 2.4, Vector2(0.12, 0.24), feather_a)
	_feathers_b = FxKit.particles(self, FxKit.blob_material(feather_b.darkened(0.25)), 6, 1.5, Vector2(1.0, 3.0), 80.0, 0.0, 2.0, Vector2(0.10, 0.2), feather_b)
	_gust = FxKit.particles(self, dot, 9, 0.42, Vector2(3.5, 6.5), 26.0, 0.0, 0.0, Vector2(0.35, 0.7), Color(1.0, 1.0, 1.0, 0.42))
	_gust.direction = Vector3.DOWN
	_dust = FxKit.particles(self, dot, 12, 0.6, Vector2(1.6, 3.4), 180.0, 0.95, -0.3, Vector2(0.35, 0.7), dust_color)
	EventBus.flight_flap.connect(_on_flap)


func _on_flap(where: Vector3, burst: bool) -> void:
	var wings: Vector3 = where + Vector3.UP * wing_height
	FxKit.fire(_gust, wings)
	if burst:
		FxKit.fire(_feathers_a, wings)
		FxKit.fire(_feathers_b, wings)
	var query: PhysicsRayQueryParameters3D = PhysicsRayQueryParameters3D.create(where + Vector3.UP * 0.3, where + Vector3.DOWN * dust_below, 1)
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(query)
	if not hit.is_empty():
		FxKit.fire(_dust, (hit["position"] as Vector3) + Vector3.UP * 0.05)
