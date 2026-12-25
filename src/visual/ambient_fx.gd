class_name AmbientFx
extends Node3D
## Leben in der Luft: feiner Sprühnebel an Wasserfällen und treibende Flusen (Pollen), die der Figur folgen.

@export var player_path: NodePath
## Fußpunkte der Wasserfälle (Spielkoordinaten).
@export var mist_at: Array[Vector3] = []
@export var mist_color: Color = Color(1.0, 1.0, 1.0, 0.5)
## Feuerstellen (Spielkoordinaten): dort steigt Rauch auf.
@export var smoke_at: Array[Vector3] = []
@export var smoke_color: Color = Color(0.86, 0.84, 0.8, 0.34)
@export var mote_color: Color = Color(1.0, 0.98, 0.78, 0.8)
@export var motes: int = 36

var _player: Node3D
var _motes: CPUParticles3D


func _ready() -> void:
	var dot: StandardMaterial3D = FxKit.dot_material()
	for at: Vector3 in mist_at:
		var mist: CPUParticles3D = FxKit.particles(self, dot, 14, 1.3, Vector2(0.5, 1.3), 70.0, 0.5, -0.3, Vector2(0.5, 1.1), mist_color, true)
		mist.position = at
		mist.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		mist.emission_sphere_radius = 0.5
	for at: Vector3 in smoke_at:
		var smoke: CPUParticles3D = FxKit.particles(self, dot, 9, 3.2, Vector2(0.5, 0.9), 12.0, 0.0, -0.12, Vector2(0.35, 0.9), smoke_color, true)
		smoke.position = at
	_player = get_node_or_null(player_path) as Node3D
	if _player and motes > 0:
		_motes = FxKit.particles(self, dot, motes, 6.0, Vector2(0.1, 0.35), 180.0, 0.0, -0.05, Vector2(0.05, 0.11), mote_color, true)
		_motes.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
		_motes.emission_box_extents = Vector3(11.0, 2.5, 11.0)


func _process(_delta: float) -> void:
	if _motes and is_instance_valid(_player):
		_motes.global_position = _player.global_position + Vector3.UP * 2.2
