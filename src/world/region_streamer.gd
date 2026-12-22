class_name RegionStreamer
extends Node3D
## Lädt ein Gebiet (eigene Szene) nach, sobald Rusty näher als load_radius kommt, und gibt es ab
## unload_radius wieder frei. Solange es nicht geladen ist, steht an seiner Stelle die Fernsicht
## (einfaches Silhouetten-Modell). Eingesammeltes merkt sich GameState.taken.

@export_file("*.tscn") var cell_scene: String = ""
## Mittelpunkt des Gebiets relativ zu diesem Knoten (für die Entfernung).
@export var center: Vector3 = Vector3.ZERO
@export var load_radius: float = 80.0
@export var unload_radius: float = 110.0
@export var far_view: NodePath
@export var check_interval: float = 0.25

var cell: Node3D = null
var _loading: bool = false
var _t: float = 0.0


func _physics_process(delta: float) -> void:
	_t -= delta
	if _loading:
		_poll()
	if _t > 0.0:
		return
	_t = check_interval
	var a: Node3D = Interactable.actor(get_tree())
	if a == null:
		return
	var c: Vector3 = global_position + center
	var d: float = Vector2(a.global_position.x - c.x, a.global_position.z - c.z).length()
	if cell == null and not _loading and d < load_radius:
		ResourceLoader.load_threaded_request(cell_scene)
		_loading = true
	elif cell and d > unload_radius:
		cell.queue_free()
		cell = null
		_set_far(true)


func is_loaded() -> bool:
	return cell != null


func _poll() -> void:
	var status: ResourceLoader.ThreadLoadStatus = ResourceLoader.load_threaded_get_status(cell_scene)
	if status == ResourceLoader.THREAD_LOAD_IN_PROGRESS:
		return
	_loading = false
	if status != ResourceLoader.THREAD_LOAD_LOADED:
		push_warning("Gebiet konnte nicht geladen werden: %s" % cell_scene)
		return
	var packed: PackedScene = ResourceLoader.load_threaded_get(cell_scene) as PackedScene
	cell = packed.instantiate() as Node3D
	cell.name = "Cell"
	cell.add_to_group(&"streamed_cell")
	add_child(cell)
	_set_far(false)


func _set_far(on: bool) -> void:
	var f: Node3D = get_node_or_null(far_view) as Node3D
	if f:
		f.visible = on
