class_name TouchCamera
extends RefCounted
## Kamera-Wischen: Fingerweg -> Drehung (Grad) über EventBus.camera_drag. Kleine Glättung gegen
## ruckelige Touch-Ereignisse und ein kurzes Nachgleiten nach dem Loslassen.

var config: TouchConfig
var settings: TouchSettings
var active: bool = false
var _velocity: Vector2 = Vector2.ZERO
var _pending: Vector2 = Vector2.ZERO


func begin() -> void:
	active = true
	_velocity = Vector2.ZERO


func drag(relative: Vector2, height: float) -> void:
	var deg: Vector2 = -relative / height * config.camera_deg_per_height * (settings.camera_factor() if settings else 1.0)
	deg.y *= -config.camera_pitch_factor
	_pending += deg


func end() -> void:
	active = false
	_velocity = _velocity.limit_length(config.camera_inertia_max)


func update(delta: float) -> void:
	if active:
		var out: Vector2 = _pending * (1.0 - config.camera_smooth)
		_pending -= out
		_velocity = _velocity.lerp(out / maxf(delta, 0.001), 0.5)
		_emit(out)
	elif _velocity.length() > 2.0:
		_velocity *= exp(-delta / maxf(config.camera_inertia, 0.01))
		_emit(_velocity * delta + _pending)
		_pending = Vector2.ZERO
	else:
		_velocity = Vector2.ZERO


func _emit(deg: Vector2) -> void:
	if deg.length_squared() > 0.0:
		EventBus.camera_drag.emit(Vector2(deg.x, deg.y))
