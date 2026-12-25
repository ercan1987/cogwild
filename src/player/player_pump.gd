class_name PlayerPump
extends Node
## Hängt den Schwell-Effekt (LimbPump) an das Skelett der Figur und reicht Aufträge durch: player.pump.pump([...], 1.5, 0.3).

var _mod: LimbPump


func _ready() -> void:
	_attach.call_deferred()


func _attach() -> void:
	var found: Array[Node] = get_parent().find_children("*", "Skeleton3D", true, false)
	if found.is_empty():
		return
	_mod = LimbPump.new()
	found[0].add_child(_mod)


func pump(names: Array, peak: float, seconds: float, delay: float = 0.0) -> void:
	if _mod:
		_mod.pump(names, peak, seconds, delay)
