class_name PlayerCelebration
extends Node
## Zahnrad-Jubel: Kamera fährt vor Rusty, er jubelt, Pip flattert – danach geht es weiter.
## Reagiert auf EventBus.gear_celebration_started und meldet gear_celebration_finished.

@export var duration: float = 2.4
@export var camera_distance: float = 4.2
@export var camera_pitch_deg: float = 6.0

@onready var player: Player = owner as Player

var _zone: CameraZone
var _busy: bool = false


func _ready() -> void:
	EventBus.gear_celebration_started.connect(_on_started)


func _on_started(gear: Node3D) -> void:
	if _busy:
		return
	_busy = true
	var quips: PackedStringArray = (gear as Collectible).quip_ids if gear is Collectible else PackedStringArray()
	player.anim.play_override(&"Cheer", duration)
	_zone = CameraZone.new()
	_zone.yaw_deg = rad_to_deg(player.facing) + 180.0
	_zone.pitch_deg = camera_pitch_deg
	_zone.distance = camera_distance
	add_child(_zone)
	EventBus.camera_zone_entered.emit(_zone)
	await get_tree().create_timer(duration).timeout
	EventBus.camera_zone_exited.emit(_zone)
	_zone.queue_free()
	_busy = false
	EventBus.gear_celebration_finished.emit()
	if not quips.is_empty():   # Spruch von Pip oder Stichelei der Baronin
		EventBus.dialogue_requested.emit(quips, self)
