class_name BasinPump
extends Interactable
## Pumpe zwischen zwei Becken: pumpt "source" leer in "target". Geht nur, wenn das Ziel Platz hat.
## Ohne target pumpt sie ins Moor – das nimmt nur bei Ebbe (Morgen) Wasser auf.

@export var source: NodePath
@export var target: NodePath
@export var moor_phase: int = 0
@export var wheel_path: NodePath = ^"Model/Wheel"


func _setup() -> void:
	prompt_id = "prompt_pumpe"


func _interact(_by: Node3D) -> void:
	var src: WaterBasin = get_node(source) as WaterBasin
	var dst: WaterBasin = get_node_or_null(target) as WaterBasin
	if src.busy or (dst and dst.busy):
		return
	if not src.full:
		say("pumpe_leer")
		return
	if dst == null and not WorldClock.is_phase(moor_phase):
		say("pumpe_moor_voll")
		_cough()
		return
	if dst and dst.full:
		say("pumpe_ziel_voll")
		_cough()
		return
	EventBus.sfx_requested.emit("splash")
	src.set_full(false)
	if dst:
		dst.set_full(true)
	_spin(TAU * 3.0, src.drain_time)
	complete()


func _cough() -> void:
	EventBus.camera_shake.emit(0.12)
	_spin(TAU * 0.25, 0.25)


func _spin(angle: float, time: float) -> void:
	var w: Node3D = get_node_or_null(wheel_path) as Node3D
	if w:
		create_tween().tween_property(w, "rotation:z", w.rotation.z - angle, time)
