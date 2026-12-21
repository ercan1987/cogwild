class_name TideController
extends Node3D
## Gezeiten-Schalter-Logik: verschiebt ein WaterVolume (und alles unter "carry") auf den nächsten Wasserstand.
## trigger() schaltet weiter (z. B. von einem PoundSwitch über LogicCounter oder direkt aus einem Rätsel).

@export var water: NodePath
@export var levels: PackedFloat32Array = [0.0, 4.0]  ## absolute Oberflächenhöhen (y)
@export var duration: float = 3.0

var _i: int = 0


func trigger() -> void:
	var w: Node3D = get_node_or_null(water) as Node3D
	if w == null or levels.size() < 2:
		return
	_i = (_i + 1) % levels.size()
	EventBus.camera_shake.emit(0.2)
	var t: Tween = create_tween().set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	t.tween_property(w, "global_position:y", levels[_i], duration)


## Für Schalter, die wieder zurückspringen dürfen.
func untrigger() -> void:
	trigger()


func level() -> float:
	return levels[_i]
