class_name ZoneLod
extends Node
## Große Landschaft in Sektoren: Nahe Sektoren zeigen ihre ausgearbeiteten Netze, ferne nur eine grobe Fernform. Die Netze heißen
## <Art>_<Gürtel>_<Sektor> (z. B. Fels_3_2, Gras_3_2), die Fernform Fern_<Gürtel>_<Sektor>. Gemessen wird der Abstand der Kamera zum
## Rahmen des Sektors. Am PC reicht die Nähe weit, im Browser und auf dem Handy kurz – so bleibt das Budget an Dreiecken eingehalten.

@export var near: NodePath
@export var far: NodePath
@export var distance_pc: float = 260.0
@export var distance_simple: float = 78.0
## So viel weiter muss die Kamera weg sein, bis ein naher Sektor wieder zur Fernform wird (verhindert Flackern an der Grenze).
@export var hysteresis: float = 12.0
@export var interval: float = 0.25

var _zones: Dictionary[String, Zone] = {}
var _distance: float = 0.0
var _wait: float = 0.0


class Zone:
	var detail: Array[MeshInstance3D] = []
	var coarse: MeshInstance3D
	var box: AABB
	var shown: bool = true


func _ready() -> void:
	_distance = distance_pc if RenderingServer.get_current_rendering_method() == "forward_plus" else distance_simple
	var far_root: Node = get_node_or_null(far)
	if far_root:
		for mesh: MeshInstance3D in far_root.find_children("Fern_*", "MeshInstance3D", true, false):
			var zone: Zone = Zone.new()
			zone.coarse = mesh
			zone.box = mesh.global_transform * mesh.get_aabb()
			mesh.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			_zones[String(mesh.name).trim_prefix("Fern_")] = zone
	var near_root: Node = get_node_or_null(near)
	if near_root:
		for mesh: MeshInstance3D in near_root.find_children("*", "MeshInstance3D", true, false):
			var key: String = String(mesh.name).get_slice("_", 1) + "_" + String(mesh.name).get_slice("_", 2)
			if _zones.has(key):
				_zones[key].detail.append(mesh)
	_update()


func _process(delta: float) -> void:
	_wait -= delta
	if _wait <= 0.0:
		_wait = interval
		_update()


func _update() -> void:
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam == null:
		return
	var eye: Vector3 = cam.global_position
	for key: String in _zones:
		var zone: Zone = _zones[key]
		var nearest: Vector3 = eye.clamp(zone.box.position, zone.box.end)
		var show: bool = eye.distance_to(nearest) < _distance + (hysteresis if zone.shown else 0.0)
		if show != zone.shown or zone.coarse.visible == show:
			zone.shown = show
			zone.coarse.visible = not show
			for mesh: MeshInstance3D in zone.detail:
				mesh.visible = show


## Wie viele Sektoren gerade ausgearbeitet zu sehen sind (für Messungen).
func near_count() -> int:
	var count: int = 0
	for key: String in _zones:
		count += int(_zones[key].shown)
	return count
