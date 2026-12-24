@tool
class_name BirdLook
extends Node3D
## Odettes Aussehen: schaltet zwischen den Haltungen um (Flügel in der Hüfte, präsentierend, fliegend) und gleicht
## das Federlicht für Browser und Handy an. Ohne Skelett ist jede Flügelstellung ein fertiges Netz.

enum Pose { HUEFTE, PRAESENTIEREN, FLIEGEN }

const PARTS: Array[String] = ["Odette_Steht", "Odette_Zeigt", "Odette_Fliegt"]

@export var pose: Pose = Pose.HUEFTE:
	set(value):
		pose = value
		_show_pose()
@export var hover_height: float = 0.34
@export var feather: ShaderMaterial

var _t: float = 0.0


func _ready() -> void:
	if feather and RenderingServer.get_current_rendering_method() != "forward_plus":
		feather.set_shader_parameter(&"light_scale", 0.75)
	_show_pose()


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
