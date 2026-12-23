class_name CameraFlight
extends Node3D
## Einstiegs-Kameraflug beim allerersten Betreten einer Welt (kein Speicherstand): fliegt über
## "points" (Kamera-Positionen) mit Blick auf "looks", danach zurück zu Rusty und Pip/Rusty sagen,
## worum es geht ("dialogue_ids"). Springen überspringt. In Tests (headless) aus, außer "allowed" ist an.

static var allowed: bool = DisplayServer.get_name() != "headless"

@export var points: PackedVector3Array = []
@export var looks: PackedVector3Array = []
@export var seconds_per_leg: float = 2.6
@export var dialogue_ids: PackedStringArray = []
@export var skip_after: float = 0.5

var _cam: Camera3D
var playing: bool = false


func _ready() -> void:
	top_level = true
	_cam = Camera3D.new()
	_cam.fov = 62.0
	add_child(_cam)
	_start.call_deferred()


func _start() -> void:
	await get_tree().create_timer(0.3).timeout
	var saved: bool = SaveManager.has_save(GameState.world_id)
	print("Einstiegsflug: erlaubt=%s, Spielstand=%s, Welt=%s" % [allowed, saved, GameState.world_id])
	if not allowed or points.size() < 2 or saved:
		return
	await play()


func play() -> void:
	var player: Player = get_tree().get_first_node_in_group(&"player") as Player
	var prev: Camera3D = get_viewport().get_camera_3d()
	playing = true
	if player:
		player.set_locked(&"flight", true)
	_cam.current = true
	var total: float = seconds_per_leg * (points.size() - 1)
	var t: float = 0.0
	while t < total and not (t > skip_after and Input.is_action_just_pressed(&"jump")):
		var k: float = t / seconds_per_leg
		var i: int = mini(int(k), points.size() - 2)
		var f: float = smoothstep(0.0, 1.0, k - i)
		_cam.global_position = points[i].lerp(points[i + 1], f)
		var look: Vector3 = looks[mini(i, looks.size() - 1)].lerp(looks[mini(i + 1, looks.size() - 1)], f)
		_cam.look_at(look, Vector3.UP)
		await get_tree().process_frame
		t += get_process_delta_time()
	if prev:
		prev.current = true
	if player:
		player.set_locked(&"flight", false)
	playing = false
	if not dialogue_ids.is_empty():
		EventBus.dialogue_requested.emit(dialogue_ids, self)
