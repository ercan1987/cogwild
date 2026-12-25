class_name SplashCrown
extends MeshInstance3D
## Wasserkrone: ein nach oben offener Kelch mit gezackter Kante (Shader splash_crown), der aufschießt, sich weitet und zusammenfällt.

const SEGMENTS: int = 20
const SHADER: Shader = preload("res://assets/shaders/splash_crown.gdshader")

static var _shape: ArrayMesh

var _tween: Tween


static func make(parent: Node, color: Color) -> SplashCrown:
	var crown: SplashCrown = SplashCrown.new()
	var m: ShaderMaterial = ShaderMaterial.new()
	m.shader = SHADER
	m.set_shader_parameter(&"tint", color)
	crown.mesh = _cup()
	crown.material_override = m
	crown.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	crown.visible = false
	crown.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	parent.add_child(crown)
	return crown


## Kelch mit Durchmesser 1 oben, 0,6 unten und Höhe 1; die Größe kommt über scale.
static func _cup() -> ArrayMesh:
	if _shape:
		return _shape
	var st: SurfaceTool = SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i: int in SEGMENTS:
		var corners: Array[Vector2] = [Vector2(i, 0), Vector2(i + 1, 0), Vector2(i + 1, 1), Vector2(i, 0), Vector2(i + 1, 1), Vector2(i, 1)]
		for c: Vector2 in corners:
			var angle: float = c.x / SEGMENTS * TAU
			var radius: float = lerpf(0.3, 0.5, c.y)
			st.set_uv(Vector2(c.x / SEGMENTS, c.y))
			st.add_vertex(Vector3(cos(angle) * radius, c.y, sin(angle) * radius))
	_shape = st.commit()
	return _shape


## Lässt die Krone an einer Stelle aufschießen: width = Durchmesser am Ende, height = größte Höhe.
func burst(at: Vector3, width: float, height: float, seconds: float) -> void:
	global_position = at
	rotation.y = randf() * TAU
	scale = Vector3(width * 0.4, height * 0.15, width * 0.4)
	visible = true
	var m: ShaderMaterial = material_override as ShaderMaterial
	m.set_shader_parameter(&"fade", 1.0)
	if _tween:
		_tween.kill()
	_tween = create_tween()
	_tween.tween_property(self, "scale", Vector3(width * 0.8, height, width * 0.8), seconds * 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	_tween.tween_property(self, "scale", Vector3(width, height * 0.25, width), seconds * 0.65).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_tween.parallel().tween_property(m, "shader_parameter/fade", 0.0, seconds * 0.65).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	_tween.tween_callback(set_visible.bind(false))
