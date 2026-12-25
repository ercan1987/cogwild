class_name Carryable
extends Interactable
## Tragbarer Gegenstand (Hemmung, Sicherung, Ventilrad …). Marlo hebt ihn mit F auf seinen Hut (Odette stützt von hinten) und
## legt ihn mit F wieder ab (vor sich auf den Boden). Fällt er ins Wasser oder in die Tiefe,
## kehrt er an den letzten Ablageplatz zurück. Eine ItemSocket nimmt ihn passend auf.

@export var item_id: StringName = &"hemmung"
@export var carry_lift: float = 0.0   ## so hoch liegt der Ursprung des Gegenstands über der Hutkrone (0 = seine Unterseite ist sein Ursprung)
@export var start_hidden: bool = false

var carrier: Player = null
var placed: bool = false
var _home: Transform3D
var _drop_frame: int = -1
var _pick_frame: int = -1


func _setup() -> void:
	prompt_id = "prompt_tragen"
	radius = 1.6
	_home = global_transform
	if start_hidden:
		visible = false
		active = false


## Belohnung (z. B. Tresor öffnet sich): Gegenstand erscheint.
func trigger() -> void:
	visible = true
	active = true
	scale = Vector3.ONE * 0.05
	create_tween().set_trans(Tween.TRANS_BACK).set_ease(Tween.EASE_OUT).tween_property(self, "scale", Vector3.ONE, 0.4)


func can_use() -> bool:
	return carrier == null and not placed and Engine.get_process_frames() != _drop_frame


func _interact(by: Node3D) -> void:
	var p: Player = by as Player
	if p == null or p.carrying != null:
		return
	carrier = p
	_pick_frame = Engine.get_process_frames()
	p.carrying = self
	EventBus.sfx_requested.emit("tag")
	say("tragen_hinweis")


func _physics_process(_delta: float) -> void:
	if carrier == null:
		return
	global_position = carrier.anim.carry_point() + Vector3.UP * carry_lift
	rotation.y = carrier.visual.rotation.y
	if carrier.global_position.y < carrier.kill_height + 2.0:
		drop_home()


## Ablegen im selben Takt wie das Aufheben (_process), damit ein Tastendruck nicht beides auslöst.
func _process(delta: float) -> void:
	super(delta)
	if carrier and Engine.get_process_frames() > _pick_frame and Input.is_action_just_pressed(&"interact") \
			and not carrier.input_locked and not _socket_near():
		_drop()


func _socket_near() -> bool:
	for n: Node in get_tree().get_nodes_in_group(&"item_socket"):
		var s: Interactable = n as Interactable
		if s.is_near() and s.can_use():
			return true
	return false


func _drop() -> void:
	var front: Vector3 = carrier.global_position + Vector3(0, 0.5, 0) - carrier.visual.global_transform.basis.z * 1.2
	var hit: Dictionary = get_world_3d().direct_space_state.intersect_ray(PhysicsRayQueryParameters3D.create(front, front + Vector3.DOWN * 4.0, 1))
	_release()
	if hit.is_empty() or _in_water(hit["position"] as Vector3):
		drop_home()
		return
	global_position = hit["position"] as Vector3
	_home = global_transform
	EventBus.progress_changed.emit()


func _in_water(at: Vector3) -> bool:
	for w: Node in get_tree().get_nodes_in_group(&"water"):
		var wv: WaterVolume = w as WaterVolume
		if wv.visible and wv.monitoring and at.y < wv.surface_y() - 0.2 and absf(at.x - wv.global_position.x) < wv.size.x * 0.5 \
				and absf(at.z - wv.global_position.z) < wv.size.z * 0.5:
			return true
	return false


## Zurück zum letzten sicheren Platz.
func drop_home() -> void:
	_release()
	global_transform = _home
	say("tragen_zurueck")


## In eine Halterung eingesetzt: bleibt dort.
func place_at(xform: Transform3D) -> void:
	_release()
	placed = true
	active = false
	global_transform = xform
	complete()


func _release() -> void:
	_drop_frame = Engine.get_process_frames()
	if carrier:
		carrier.carrying = null
	carrier = null


func save_state() -> Variant:
	var t: Transform3D = global_transform if carrier == null else _home
	return {"pos": [t.origin.x, t.origin.y, t.origin.z], "shown": visible, "placed": placed}


func load_state(v: Variant) -> void:
	var d: Dictionary = v
	var pos: Array = d.get("pos", [])
	if pos.size() == 3:
		global_position = Vector3(pos[0], pos[1], pos[2])
		_home = global_transform
	visible = bool(d.get("shown", visible))
	active = visible and not bool(d.get("placed", false))
	placed = bool(d.get("placed", false))
