@tool
class_name BirdLook
extends Node3D
## Odettes Aussehen: schaltet zwischen den Haltungen (stehend, schwebend) um und gleicht das Federlicht
## für Browser und Handy an. Ohne Skelett sind die beiden Flügelstellungen zwei fertige Netze.

@export var flying: bool = false:
	set(value):
		flying = value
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
	var target: float = hover_height + sin(_t * 1.8) * 0.045 if flying else 0.0
	var body: Node3D = $Modell
	body.position.y = lerpf(body.position.y, target, 1.0 - exp(-6.0 * delta))


func _show_pose() -> void:
	if not is_inside_tree():
		return
	for part: String in ["Odette_Steht", "Odette_Steht_Arm"]:
		(get_node("Modell/" + part) as Node3D).visible = not flying
	for part: String in ["Odette_Fliegt", "Odette_Fliegt_Arm"]:
		(get_node("Modell/" + part) as Node3D).visible = flying
