class_name FallCatcher
extends Node3D
## Rücksetzpunkt für hohe Aufstiege (z. B. Etagen im Stumpf): Fällt Rusty durch die Box "size" (lokal,
## Mitte = Knoten), landet er nicht ganz unten, sondern wieder bei "back_to" (lokal). Erst aktiv, wenn
## "after" erledigt ist (z. B. die Etage einmal erreicht wurde).

@export var size: Vector3 = Vector3(6, 4, 6)
@export var back_to: Vector3 = Vector3.ZERO
@export var after: NodePath
@export var min_fall_speed: float = 6.0
## Nur wer von weiter oben kommt (höchster Punkt des Sprungs/Falls), wird zurückgesetzt – wer absichtlich
## von der Etage darunter hochspringt oder hinabsteigt, nicht.
@export var min_peak_y: float = -INF


func _physics_process(_delta: float) -> void:
	var gate: Triggerable = get_node_or_null(after) as Triggerable
	if gate and not gate.is_completed:
		return
	var p: Player = get_tree().get_first_node_in_group(&"player") as Player
	if p == null or p.velocity.y > -min_fall_speed or p.input_locked or p.peak_y < min_peak_y:
		return
	var d: Vector3 = (p.global_position - global_position).abs()
	if d.x < size.x / 2 and d.y < size.y / 2 and d.z < size.z / 2:
		var xf: Transform3D = p.global_transform
		xf.origin = to_global(back_to)
		p.respawn(xf)
		EventBus.camera_shake.emit(0.1)
		EventBus.sfx_requested.emit("warp")
