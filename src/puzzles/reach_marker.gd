class_name ReachMarker
extends Triggerable
## Meldet completed, sobald Rusty (oder Pip) den Punkt erreicht – für Hinweis-Ketten und Tests.

@export var radius: float = 2.5
@export var height: float = 3.0
## Beim Erreichen: trigger() auf diesen Zielen (z. B. eine Abkürzung freischalten).
@export var reward_targets: Array[NodePath] = []


func _physics_process(_delta: float) -> void:
	if is_completed:
		set_physics_process(false)
		return
	var a: Node3D = Interactable.actor(get_tree())
	if a == null:
		return
	var d: Vector3 = a.global_position - global_position
	if Vector2(d.x, d.z).length() < radius and absf(d.y) < height:
		complete()


func _on_completed() -> void:
	for p: NodePath in reward_targets:
		var t: Node = get_node_or_null(p)
		if t and t.has_method(&"trigger"):
			t.call(&"trigger")
