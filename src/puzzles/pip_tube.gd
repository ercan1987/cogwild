class_name PipTube
extends Interactable
## Röhren-Eingang: Rusty schickt Pip allein hinein (Pip startet am Kind "Spawn").
## Als Ausgang (exit = true) holt er Pip zurück zu Rusty.

@export var exit: bool = false


func _setup() -> void:
	prompt_id = "prompt_pip_zurueck" if exit else "prompt_pip_los"
	who = 1 if exit else 0
	radius = 1.4 if exit else 1.8


## Rusty muss die Hände frei haben, um Pip loszuschicken.
func can_use() -> bool:
	var p: Player = get_tree().get_first_node_in_group(&"player") as Player
	return exit or (p != null and p.carrying == null)


func _interact(by: Node3D) -> void:
	var pip: PipSolo = get_tree().get_first_node_in_group(&"pip_solo") as PipSolo
	if pip == null:
		return
	if exit:
		pip.finish()
		return
	var spawn: Node3D = get_node_or_null(^"Spawn") as Node3D
	EventBus.sfx_requested.emit("warp")
	pip.start(spawn.global_transform if spawn else global_transform, by as Player)
	complete()
