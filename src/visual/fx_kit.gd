class_name FxKit
extends RefCounted
## Baukasten für kleine Effekte: weiche runde Teilchen als einmaliger Stoß oder stetiger Strom und flache Ringe, die sich ausbreiten.
## Alle Effekt-Knoten laufen ohne Physik-Zwischenbilder: Sie springen an ihre Stelle und würden sonst ein Bild lang am alten Ort stehen.


static func dot_material() -> StandardMaterial3D:
	var g: Gradient = Gradient.new()
	g.set_color(0, Color(1, 1, 1, 1))
	g.set_color(1, Color(1, 1, 1, 0))
	var t: GradientTexture2D = GradientTexture2D.new()
	t.gradient = g
	t.fill = GradientTexture2D.FILL_RADIAL
	t.fill_from = Vector2(0.5, 0.5)
	t.fill_to = Vector2(1.0, 0.5)
	t.width = 64
	t.height = 64
	var m: StandardMaterial3D = StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.billboard_mode = BaseMaterial3D.BILLBOARD_PARTICLES
	m.billboard_keep_scale = true
	m.vertex_color_use_as_albedo = true
	m.albedo_texture = t
	return m


## Scharf umrissener heller Punkt mit farbigem Saum. Mit blauem Saum liest er sich als Wassertropfen, auch vor hellem Schaum
## und hellem Fels; mit dunklem Saum als Brocken.
static func blob_material(rim: Color = Color(0.36, 0.7, 0.95, 1.0)) -> StandardMaterial3D:
	var m: StandardMaterial3D = dot_material()
	var g: Gradient = Gradient.new()
	g.offsets = PackedFloat32Array([0.0, 0.3, 0.74, 0.9, 0.97])
	g.colors = PackedColorArray([Color(1, 1, 1, 1), Color(1, 1, 1, 1), rim.lerp(Color.WHITE, 0.6), rim, Color(rim.r, rim.g, rim.b, 0.0)])
	(m.albedo_texture as GradientTexture2D).gradient = g
	return m


## Teilchen bleiben bis zum Anteil "until" ihrer Lebenszeit deckend und verblassen erst dann.
static func hold(p: CPUParticles3D, color: Color, until: float = 0.75) -> void:
	var ramp: Gradient = Gradient.new()
	ramp.offsets = PackedFloat32Array([0.0, until, 1.0])
	ramp.colors = PackedColorArray([color, color, Color(color.r, color.g, color.b, 0.0)])
	p.color_ramp = ramp


## Teilchen: speed = Tempo von..bis, spread = Streuwinkel um die Senkrechte, flat = wie flach die Streuung ist (1 = Scheibe),
## fall = Schwerkraft (negativ = steigt auf), size = Größe von..bis. Mit stream = true läuft der Strom dauernd.
static func particles(parent: Node, material: Material, amount: int, life: float, speed: Vector2, spread: float, flat: float, fall: float, size: Vector2,
		color: Color, stream: bool = false) -> CPUParticles3D:
	var p: CPUParticles3D = CPUParticles3D.new()
	var quad: QuadMesh = QuadMesh.new()
	quad.material = material
	p.mesh = quad
	p.emitting = stream
	p.one_shot = not stream
	p.explosiveness = 0.0 if stream else 0.92
	p.amount = amount
	p.lifetime = life
	p.local_coords = false
	p.direction = Vector3.UP
	p.spread = spread
	p.flatness = flat
	p.initial_velocity_min = speed.x
	p.initial_velocity_max = speed.y
	p.gravity = Vector3(0.0, -fall, 0.0)
	p.scale_amount_min = size.x
	p.scale_amount_max = size.y
	var grow: Curve = Curve.new()
	grow.add_point(Vector2(0.0, 0.55))
	grow.add_point(Vector2(0.3, 1.0))
	grow.add_point(Vector2(1.0, 0.1))
	p.scale_amount_curve = grow
	var ramp: Gradient = Gradient.new()
	ramp.set_color(0, color)
	ramp.set_color(1, Color(color.r, color.g, color.b, 0.0))
	p.color_ramp = ramp
	p.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	p.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	parent.add_child(p)
	return p


static func fire(p: CPUParticles3D, at: Vector3) -> void:
	p.global_position = at
	p.restart()


static func ring(parent: Node, shader: Shader, color: Color) -> MeshInstance3D:
	var m: ShaderMaterial = ShaderMaterial.new()
	m.shader = shader
	m.set_shader_parameter(&"tint", color)
	m.set_shader_parameter(&"fade", 0.0)
	var node: MeshInstance3D = MeshInstance3D.new()
	node.mesh = PlaneMesh.new()
	node.material_override = m
	node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	node.visible = false
	node.physics_interpolation_mode = Node.PHYSICS_INTERPOLATION_MODE_OFF
	parent.add_child(node)
	return node


## Lässt einen Ring an einer Stelle von einem Halbmesser zum anderen wachsen und dabei verblassen (from/to = Halbmesser der Scheibe
## in Metern; der sichtbare Ring liegt je nach Shader bei 80 bis 95 % davon).
static func spread_ring(node: MeshInstance3D, at: Vector3, from: float, to: float, seconds: float, delay: float = 0.0) -> void:
	node.global_position = at
	node.scale = Vector3(from, 1.0, from)
	node.visible = true
	var m: ShaderMaterial = node.material_override as ShaderMaterial
	m.set_shader_parameter(&"fade", 0.0 if delay > 0.0 else 1.0)
	var t: Tween = node.create_tween()
	if delay > 0.0:
		t.tween_interval(delay)
		t.tween_callback(m.set_shader_parameter.bind(&"fade", 1.0))
	t.tween_property(node, "scale", Vector3(to, 1.0, to), seconds).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_OUT)
	t.parallel().tween_property(m, "shader_parameter/fade", 0.0, seconds)
	t.tween_callback(node.set_visible.bind(false))
