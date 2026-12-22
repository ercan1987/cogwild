class_name TideFollower
extends Node
## Hebt/senkt Wasserflächen (oder andere Knoten) je Tageszeit auf eine feste Höhe:
## levels[i] = Oberflächenhöhe (y) zur Tageszeit i (Morgen = Ebbe, Abend = Flut).

@export var targets: Array[NodePath] = []
@export var levels: PackedFloat32Array = [-3.0, 0.0, 2.0, 0.0]
@export var duration: float = 3.0


func _ready() -> void:
	EventBus.world_time_changed.connect(_apply.bind(true))
	_apply(WorldClock.phase, false)


func level_for(phase: int) -> float:
	return levels[clampi(phase, 0, levels.size() - 1)]


func _apply(phase: int, smooth: bool) -> void:
	for p: NodePath in targets:
		var n: Node3D = get_node_or_null(p) as Node3D
		if n == null:
			continue
		if smooth:
			create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT) \
				.tween_property(n, "global_position:y", level_for(phase), duration)
		else:
			n.global_position.y = level_for(phase)
