@tool
class_name ScrewPath
extends Path3D
## Verteilt im Editor automatisch "count" Schrauben gleichmäßig entlang der gezeichneten Kurve.
## Die Schrauben werden nicht in der Szene gespeichert, sondern beim Laden neu erzeugt –
## einfach die Kurve ziehen oder "count" ändern, der Rest passiert von selbst.

@export_range(1, 50) var count: int = 8:
	set(v):
		count = v
		_queue_rebuild()
@export var screw_scene: PackedScene = preload("res://scenes/gameplay/collectibles/screw.tscn"):
	set(v):
		screw_scene = v
		_queue_rebuild()
@export var height: float = 0.7:
	set(v):
		height = v
		_queue_rebuild()
@export var include_end: bool = true:
	set(v):
		include_end = v
		_queue_rebuild()

var _pending: bool = false


func _ready() -> void:
	curve_changed.connect(_queue_rebuild)
	_rebuild()


func _queue_rebuild() -> void:
	if _pending or not is_inside_tree():
		return
	_pending = true
	_rebuild.call_deferred()


func _rebuild() -> void:
	_pending = false
	for c: Node in get_children():
		if c.has_meta(&"screw_path"):
			remove_child(c)
			c.queue_free()
	if curve == null or screw_scene == null or curve.get_baked_length() <= 0.0:
		return
	var length: float = curve.get_baked_length()
	var steps: int = maxi(1, count - 1) if include_end else count
	for i in count:
		var s: Node3D = screw_scene.instantiate() as Node3D
		s.set_meta(&"screw_path", true)
		var d: float = length * (float(i) / float(steps) if count > 1 else 0.5)
		s.position = curve.sample_baked(minf(d, length)) + Vector3.UP * height
		add_child(s)  # bewusst ohne owner: wird nicht gespeichert, nur erzeugt
