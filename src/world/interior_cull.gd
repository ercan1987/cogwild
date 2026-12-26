class_name InteriorCull
extends Node
## Innenraum im Berg (Höhle, Halle). Das Spiel rechnet keine Verdeckung: Ohne Hilfe zeichnet es von draußen den Inhalt der Höhle
## mit und von drinnen den halben Berg. Dieser Knoten schaltet nach dem Ort der Kamera um:
## - Kamera im Innenraum (einer der Kästen oder Röhren): Die Außenwelt in "outside" wird ausgeblendet.
## - Kamera weder drinnen noch nahe am Zugang: Der Inhalt in "inside" wird ausgeblendet.
## - Kamera nicht drinnen: Alles in "deep" wird ausgeblendet – was man vom Zugang aus ohnehin nicht sieht. Am Zugang stehen
##   sonst Berg und Höhle zugleich im Bild, und das sprengt das Budget von Browser und Handy.
## Ausgeblendet heißt nur: nicht gezeichnet. Stoßflächen, Wasser und Sammelsachen arbeiten weiter.

## Kästen des Innenraums in Weltkoordinaten.
@export var boxes: Array[AABB] = []
## Röhren des Innenraums: je zwei Punkte (Anfang, Ende) in Weltkoordinaten, mit diesem Radius.
@export var tubes: PackedVector3Array = []
@export var tube_radius: float = 4.0
## Zugang von außen: In diesem Umkreis ist der Inhalt schon zu sehen.
@export var approach: Vector3 = Vector3.ZERO
@export var approach_radius: float = 30.0
@export var outside: Array[NodePath] = []
@export var inside: Array[NodePath] = []
@export var deep: Array[NodePath] = []
@export var interval: float = 0.2

var _in: bool = false
var _near: bool = true
var _wait: float = 0.0


func _ready() -> void:
	_show.call_deferred(deep, false)
	_update.call_deferred()


func _process(delta: float) -> void:
	_wait -= delta
	if _wait <= 0.0:
		_wait = interval
		_update()


func is_inside(at: Vector3) -> bool:
	for box: AABB in boxes:
		if box.has_point(at):
			return true
	for i: int in range(0, tubes.size() - 1, 2):
		if Geometry3D.get_closest_point_to_segment(at, tubes[i], tubes[i + 1]).distance_to(at) < tube_radius:
			return true
	return false


func _update() -> void:
	var cam: Camera3D = get_viewport().get_camera_3d()
	if cam == null:
		return
	var at: Vector3 = cam.global_position
	var now_in: bool = is_inside(at)
	var now_near: bool = now_in or at.distance_to(approach) < approach_radius
	if now_in != _in:
		_in = now_in
		_show(outside, not now_in)
		_show(deep, now_in)
	if now_near != _near:
		_near = now_near
		_show(inside, now_near)


func _show(paths: Array[NodePath], on: bool) -> void:
	for path: NodePath in paths:
		var n: Node3D = get_node_or_null(path) as Node3D
		if n:
			n.visible = on
