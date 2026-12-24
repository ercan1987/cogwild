@tool
class_name BirdLook
extends Node3D
## Odettes Aussehen: schaltet zwischen den Haltungen um (Flügel in der Hüfte, präsentierend, fliegend), öffnet den Schnabel
## und gleicht das Federlicht für Browser und Handy an. Ohne Skelett ist jede Flügelstellung ein fertiges Netz.

enum Pose { HUEFTE, PRAESENTIEREN, FLIEGEN }

const PARTS: Array[String] = ["Odette_Steht", "Odette_Zeigt", "Odette_Fliegt"]
## Formschlüssel „Schnabel_auf“ (tools/blender/odette/odette_mouth.py) liegt auf Kopf und Mundhöhle.
const BEAK_SHAPE: StringName = &"Schnabel_auf"
const BEAK_PARTS: Array[String] = ["Odette_Fell", "Odette_Mund"]

@export var pose: Pose = Pose.HUEFTE:
	set(value):
		pose = value
		_show_pose()
## Schnabel: 0 = geschlossen, 1 = weit offen. Zum Sprechen, Picken und Fressen von außen animieren.
@export_range(0.0, 1.0) var beak_open: float = 0.0:
	set(value):
		beak_open = clampf(value, 0.0, 1.0)
		_show_beak()
@export var hover_height: float = 0.34
@export var feather: ShaderMaterial

var _t: float = 0.0


func _ready() -> void:
	if feather and RenderingServer.get_current_rendering_method() != "forward_plus":
		feather.set_shader_parameter(&"light_scale", 0.75)
	_show_pose()
	_show_beak()


func _process(delta: float) -> void:
	if Engine.is_editor_hint():
		return
	_t += delta
	var target: float = hover_height + sin(_t * 1.8) * 0.045 if pose == Pose.FLIEGEN else 0.0
	var body: Node3D = $Modell
	body.position.y = lerpf(body.position.y, target, 1.0 - exp(-6.0 * delta))


func _show_pose() -> void:
	if not is_inside_tree():
		return
	for i: int in PARTS.size():
		(get_node("Modell/" + PARTS[i]) as Node3D).visible = i == pose
		(get_node("Modell/" + PARTS[i] + "_Arm") as Node3D).visible = i == pose


func _show_beak() -> void:
	if not is_inside_tree():
		return
	for part: String in BEAK_PARTS:
		var mesh: MeshInstance3D = get_node_or_null("Modell/" + part) as MeshInstance3D
		var shape: int = mesh.find_blend_shape_by_name(BEAK_SHAPE) if mesh else -1
		if shape >= 0:
			mesh.set_blend_shape_value(shape, beak_open)
