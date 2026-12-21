class_name NutSpitter
extends Node
## Muttern-Spucker: im Ego-Blick spuckt Pip mit "Angriff" Muttern in Blickrichtung.
## Zeigt dafür ein Fadenkreuz. Muttern treffen "hittable"-Ziele (Typ "nut").

@export var nut_scene: PackedScene = preload("res://scenes/gameplay/projectiles/nut.tscn")
@export var cooldown: float = 0.28
@export var speed: float = 30.0

@onready var player: Player = owner as Player
@onready var _crosshair: CanvasLayer = $Crosshair

var _active: bool = false
var _cool: float = 0.0


func _ready() -> void:
	_crosshair.visible = false
	EventBus.first_person_toggled.connect(func(on: bool) -> void:
		_active = on
		_crosshair.visible = on)


func _process(delta: float) -> void:
	_cool -= delta
	if not _active or _cool > 0.0 or not Input.is_action_just_pressed(&"attack"):
		return
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam == null:
		return
	_cool = cooldown
	var nut: NutProjectile = nut_scene.instantiate() as NutProjectile
	var dir: Vector3 = -cam.global_basis.z
	player.get_parent().add_child(nut)
	nut.launch(cam.global_position + dir * 0.6 + Vector3.DOWN * 0.15, dir * speed, player)
