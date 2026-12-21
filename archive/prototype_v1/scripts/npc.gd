extends Node3D
## Sprechende Figur. talk_fn liefert {"lines": [[wer, text], ...], "done": Callable}.

var who := "kurbel"
var talk_fn: Callable
var interact_radius := 3.4
var model: Node3D
var parts := {}
var t := 0.0
var face_player := true
var label: Label3D


func setup(w: String, pos: Vector3, fn: Callable, yaw := 0.0) -> Node3D:
	who = w
	position = pos
	talk_fn = fn
	rotation.y = yaw
	return self


func _ready() -> void:
	add_to_group("interactable")
	model = CharModels.build(who)
	add_child(model)
	parts = model.get_meta("parts")
	t = randf() * 5.0


func _process(delta: float) -> void:
	t += delta
	var body: Node3D = parts.get("body")
	if body:
		body.scale = Vector3(1.0 + sin(t * 2.2) * 0.02, 1.0 - sin(t * 2.2) * 0.02, 1.0)
	var head: Node3D = parts.get("head")
	if head:
		head.rotation.z = sin(t * 1.3) * 0.06
	var key: Node3D = parts.get("key")
	if key:
		key.rotation.y += delta * 1.5
	if face_player:
		var p := get_tree().get_first_node_in_group("player") as Node3D
		if p and p.global_position.distance_to(global_position) < 9.0:
			var d := p.global_position - global_position
			model.rotation.y = lerp_angle(model.rotation.y, atan2(-d.x, -d.z) - rotation.y, delta * 4.0)


func interact(_p: Node) -> void:
	if not talk_fn.is_valid() or not Game.main:
		return
	var r: Dictionary = talk_fn.call()
	if r.is_empty():
		return
	Game.main.dialogue(r.get("lines", []), r.get("done", Callable()))
