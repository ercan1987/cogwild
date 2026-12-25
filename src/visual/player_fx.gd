class_name PlayerFx
extends Node3D
## Effekte rund um die Figur: Staub beim Abspringen und Landen, Kamerawackeln bei harter Landung; alles rund ums Wasser
## (Platschen, Gischt, Schaum, Tropfen) macht der Kindknoten WaterFx, den dieses Skript anlegt.

@export var player_path: NodePath
@export var ring_shader: Shader
@export var dust_color: Color = Color(1.0, 0.93, 0.74, 0.75)
## Ab dieser Fallhöhe (m) wackelt die Kamera beim Landen.
@export var hard_landing: float = 3.5

var water: WaterFx
var _player: Player
var _dust: CPUParticles3D
var _puff: CPUParticles3D
var _was_floor: bool = true


func _ready() -> void:
	_player = get_node_or_null(player_path) as Player
	if _player == null:
		set_physics_process(false)
		return
	var dot: StandardMaterial3D = FxKit.dot_material()
	_dust = FxKit.particles(self, dot, 14, 0.55, Vector2(1.2, 2.8), 180.0, 0.92, -0.6, Vector2(0.35, 0.75), dust_color)
	_puff = FxKit.particles(self, dot, 7, 0.4, Vector2(0.6, 1.5), 180.0, 0.85, -0.4, Vector2(0.25, 0.45), dust_color)
	water = WaterFx.new()
	water.name = "Wasser"
	water.ring_shader = ring_shader
	water.player = _player
	add_child(water)
	EventBus.player_landed.connect(_on_landed)


func _physics_process(_delta: float) -> void:
	if not is_instance_valid(_player):
		set_physics_process(false)
		return
	var on_floor: bool = _player.is_on_floor()
	if _was_floor and not on_floor and _player.velocity.y > 2.0 and _player.swim.water == null:
		FxKit.fire(_puff, _player.global_position + Vector3.UP * 0.05)
	_was_floor = on_floor


func _on_landed(jump_height: float) -> void:
	if not is_instance_valid(_player) or _player.swim.water != null:
		return
	FxKit.fire(_dust, _player.global_position + Vector3.UP * 0.05)
	if jump_height > hard_landing:
		EventBus.camera_shake.emit(0.2)
