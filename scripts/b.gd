class_name B
extends Object
## Baukasten: Materialien, prozedurale Texturen, Grundformen, Kulleraugen, Zahnrad-Meshes.
## Alles wird im Code erzeugt – keine fremden Assets.

static var _mats := {}
static var _texs := {}
static var _meshes := {}

# ------------------------------------------------------------------ Farben (Rare-Palette)
const GOLD := Color(1.0, 0.78, 0.18)
const RUST := Color(0.72, 0.33, 0.16)
const GRASS := Color(0.36, 0.74, 0.27)
const GRASS_DARK := Color(0.22, 0.55, 0.2)
const DIRT := Color(0.66, 0.47, 0.28)
const ROCK := Color(0.62, 0.52, 0.44)
const SAND := Color(0.96, 0.86, 0.6)
const WOOD := Color(0.62, 0.4, 0.22)
const RED := Color(0.9, 0.2, 0.18)
const BLUE := Color(0.22, 0.5, 0.95)
const WHITE := Color(1, 1, 1)
const BLACK := Color(0.05, 0.04, 0.05)

# ------------------------------------------------------------------ Materialien

static func mat(c: Color, rough := 0.9, emission := 0.0, unshaded := false) -> StandardMaterial3D:
	var key := "%s|%s|%s|%s" % [c.to_html(), rough, emission, unshaded]
	if _mats.has(key):
		return _mats[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	m.metallic_specular = 0.25 if rough > 0.5 else 0.6
	if emission > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emission
	if unshaded:
		m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	if c.a < 0.99:
		m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	_mats[key] = m
	return m


static func shiny(c: Color) -> StandardMaterial3D:
	var key := "shiny|" + c.to_html()
	if _mats.has(key):
		return _mats[key]
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.metallic = 0.55
	m.roughness = 0.28
	m.metallic_specular = 0.9
	m.emission_enabled = true
	m.emission = c * 0.35
	m.rim_enabled = true
	m.rim = 0.6
	_mats[key] = m
	return m


static func tmat(tex_name: String, c: Color, scale := 0.25, vcol := false) -> StandardMaterial3D:
	var key := "t|%s|%s|%s|%s" % [tex_name, c.to_html(), scale, vcol]
	if _mats.has(key):
		return _mats[key]
	var m := StandardMaterial3D.new()
	m.albedo_texture = tex(tex_name)
	m.albedo_color = c
	m.roughness = 0.95
	m.metallic_specular = 0.2
	m.uv1_triplanar = true
	m.uv1_world_triplanar = true
	m.uv1_scale = Vector3.ONE * scale
	m.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS
	if vcol:
		m.vertex_color_use_as_albedo = true
	_mats[key] = m
	return m

# ------------------------------------------------------------------ prozedurale Texturen

static func tex(name: String) -> Texture2D:
	if _texs.has(name):
		return _texs[name]
	var s := 128
	var img := Image.create(s, s, false, Image.FORMAT_RGBA8)
	var n := FastNoiseLite.new()
	n.seed = name.hash()
	n.frequency = 0.05
	var n2 := FastNoiseLite.new()
	n2.seed = name.hash() + 7
	n2.frequency = 0.22
	for y in s:
		for x in s:
			var v := 1.0
			# nahtlos: Rauschen auf einem Torus abtasten
			var a := TAU * x / s
			var b2 := TAU * y / s
			var big := n.get_noise_3d(cos(a) * 20.0, sin(a) * 20.0, cos(b2) * 20.0 + sin(b2) * 13.0)
			var fine := n2.get_noise_3d(cos(a) * 30.0, sin(a) * 30.0, cos(b2) * 30.0 + sin(b2) * 21.0)
			match name:
				"grass":
					v = 0.86 + big * 0.12 + fine * 0.1
					if fmod(x * 7.0 + y * 3.0 + int(fine * 40.0), 23.0) < 1.2:
						v += 0.12
				"rock":
					var band := sin((y + big * 14.0) * 0.32)
					v = 0.8 + band * 0.1 + fine * 0.1 + big * 0.08
				"sand":
					v = 0.92 + fine * 0.06 + big * 0.04
				"dirt":
					v = 0.84 + big * 0.12 + fine * 0.12
				"wood":
					var plank := int(y / 16.0)
					var grain := sin((x + plank * 37) * 0.35 + big * 8.0) * 0.06
					v = 0.82 + grain + fine * 0.05
					if y % 16 < 1 or (x + plank * 41) % 64 < 1:
						v = 0.5
				"brick":
					var row := int(y / 16.0)
					var off := 16 if row % 2 == 1 else 0
					v = 0.86 + fine * 0.08 + big * 0.06
					if y % 16 < 2 or (x + off) % 32 < 2:
						v = 0.55
				"roof":
					var r := int(y / 12.0)
					var o2 := 8 if r % 2 == 1 else 0
					v = 0.85 + fine * 0.07 - (y % 12) * 0.012
					if (x + o2) % 16 < 1:
						v = 0.55
				"metal":
					v = 0.86 + big * 0.05 + fine * 0.04
					if (x % 32 == 3 or x % 32 == 28) and (y % 32 == 3 or y % 32 == 28):
						v = 0.55
				"leaf":
					v = 0.8 + fine * 0.2 + big * 0.1
				_:
					v = 0.9 + fine * 0.1
			v = clampf(v, 0.0, 1.0)
			img.set_pixel(x, y, Color(v, v, v))
	img.generate_mipmaps()
	var t := ImageTexture.create_from_image(img)
	_texs[name] = t
	return t

# ------------------------------------------------------------------ Grundformen

static func mi(mesh: Mesh, m: Material, parent: Node = null, pos := Vector3.ZERO, rot := Vector3.ZERO, scl := Vector3.ONE) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	node.mesh = mesh
	node.material_override = m
	node.position = pos
	node.rotation_degrees = rot
	node.scale = scl
	if parent:
		parent.add_child(node)
	return node


static func sphere_mesh(r := 0.5, segs := 16) -> SphereMesh:
	var key := "sph|%s|%s" % [r, segs]
	if not _meshes.has(key):
		var m := SphereMesh.new()
		m.radius = r
		m.height = r * 2.0
		m.radial_segments = segs
		m.rings = maxi(6, segs / 2)
		_meshes[key] = m
	return _meshes[key]


static func box_mesh(size: Vector3) -> BoxMesh:
	var key := "box|%s" % size
	if not _meshes.has(key):
		var m := BoxMesh.new()
		m.size = size
		_meshes[key] = m
	return _meshes[key]


static func cyl_mesh(rt: float, rb: float, h: float, segs := 14) -> CylinderMesh:
	var key := "cyl|%s|%s|%s|%s" % [rt, rb, h, segs]
	if not _meshes.has(key):
		var m := CylinderMesh.new()
		m.top_radius = rt
		m.bottom_radius = rb
		m.height = h
		m.radial_segments = segs
		m.rings = 1
		_meshes[key] = m
	return _meshes[key]


static func capsule_mesh(r: float, h: float) -> CapsuleMesh:
	var key := "cap|%s|%s" % [r, h]
	if not _meshes.has(key):
		var m := CapsuleMesh.new()
		m.radius = r
		m.height = h
		m.radial_segments = 14
		m.rings = 6
		_meshes[key] = m
	return _meshes[key]


static func torus_mesh(ri: float, ro: float) -> TorusMesh:
	var key := "tor|%s|%s" % [ri, ro]
	if not _meshes.has(key):
		var m := TorusMesh.new()
		m.inner_radius = ri
		m.outer_radius = ro
		m.rings = 18
		m.ring_segments = 8
		_meshes[key] = m
	return _meshes[key]


static func sphere(parent: Node, r: float, c, pos := Vector3.ZERO, scl := Vector3.ONE) -> MeshInstance3D:
	return mi(sphere_mesh(r), c if c is Material else mat(c), parent, pos, Vector3.ZERO, scl)


static func box(parent: Node, size: Vector3, c, pos := Vector3.ZERO, rot := Vector3.ZERO) -> MeshInstance3D:
	return mi(box_mesh(size), c if c is Material else mat(c), parent, pos, rot)


static func cyl(parent: Node, rt: float, rb: float, h: float, c, pos := Vector3.ZERO, rot := Vector3.ZERO, segs := 14) -> MeshInstance3D:
	return mi(cyl_mesh(rt, rb, h, segs), c if c is Material else mat(c), parent, pos, rot)


static func cone(parent: Node, r: float, h: float, c, pos := Vector3.ZERO, rot := Vector3.ZERO, segs := 12) -> MeshInstance3D:
	return mi(cyl_mesh(0.001, r, h, segs), c if c is Material else mat(c), parent, pos, rot)

# ------------------------------------------------------------------ statische Körper mit Kollision

static func static_box(parent: Node, pos: Vector3, size: Vector3, c, rot := Vector3.ZERO) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = pos
	body.rotation_degrees = rot
	parent.add_child(body)
	mi(box_mesh(size), c if c is Material else mat(c), body)
	var cs := CollisionShape3D.new()
	var sh := BoxShape3D.new()
	sh.size = size
	cs.shape = sh
	body.add_child(cs)
	return body


static func static_cyl(parent: Node, pos: Vector3, r: float, h: float, c, segs := 16, rt := -1.0) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = pos
	parent.add_child(body)
	mi(cyl_mesh(r if rt < 0 else rt, r, h, segs), c if c is Material else mat(c), body)
	var cs := CollisionShape3D.new()
	var sh := CylinderShape3D.new()
	sh.radius = r
	sh.height = h
	cs.shape = sh
	body.add_child(cs)
	return body


static func static_mesh(parent: Node, mesh: Mesh, m: Material, pos := Vector3.ZERO, rot := Vector3.ZERO, scl := Vector3.ONE) -> StaticBody3D:
	var body := StaticBody3D.new()
	body.position = pos
	body.rotation_degrees = rot
	body.scale = scl
	parent.add_child(body)
	mi(mesh, m, body)
	var cs := CollisionShape3D.new()
	cs.shape = mesh.create_trimesh_shape()
	body.add_child(cs)
	return body

# ------------------------------------------------------------------ Kulleraugen (das Rare-Markenzeichen)

static func eye(parent: Node3D, pos: Vector3, r: float, angry := 0.0, look := Vector3(0, 0, -1)) -> Node3D:
	var e := Node3D.new()
	e.name = "Eye"
	e.position = pos
	parent.add_child(e)
	sphere(e, r, WHITE, Vector3.ZERO, Vector3(1, 1.15, 0.85))
	var pupil := sphere(e, r * 0.5, BLACK, look.normalized() * r * 0.62, Vector3(1, 1.2, 0.6))
	pupil.name = "Pupil"
	sphere(pupil, r * 0.16, WHITE, Vector3(r * 0.15, r * 0.18, -r * 0.28))
	if angry != 0.0:
		var brow := box(e, Vector3(r * 2.2, r * 0.38, r * 0.4), BLACK, Vector3(0, r * 1.05, -r * 0.35))
		brow.rotation_degrees.z = angry
	return e


static func eyes(parent: Node3D, center: Vector3, spacing: float, r: float, angry := 0.0) -> Array:
	var l := eye(parent, center + Vector3(-spacing, 0, 0), r, -angry)
	var rr := eye(parent, center + Vector3(spacing, 0, 0), r, angry)
	return [l, rr]

# ------------------------------------------------------------------ Zahnrad- und Schrauben-Meshes

static func gear_mesh(r_out: float, r_root: float, teeth: int, thick: float, hole: float) -> ArrayMesh:
	var key := "gear|%s|%s|%s|%s|%s" % [r_out, r_root, teeth, thick, hole]
	if _meshes.has(key):
		return _meshes[key]
	var pts: Array[Vector2] = []
	for i in teeth:
		var a0 := TAU * i / teeth
		var step := TAU / teeth
		var radii := [r_root, r_out, r_out, r_root]
		var angs := [a0, a0 + step * 0.18, a0 + step * 0.42, a0 + step * 0.6]
		for k in 4:
			pts.append(Vector2(cos(angs[k]), sin(angs[k])) * radii[k])
	var inner: Array[Vector2] = []
	for p in pts:
		inner.append(p.normalized() * hole)
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_smooth_group(-1)
	var n := pts.size()
	var hz := thick * 0.5
	for i in n:
		var j := (i + 1) % n
		var o0 := pts[i]
		var o1 := pts[j]
		var i0 := inner[i]
		var i1 := inner[j]
		# Vorderseite (+z) und Rückseite (-z)
		for side in [1.0, -1.0]:
			var z: float = hz * side
			var a := Vector3(i0.x, i0.y, z)
			var b2 := Vector3(o0.x, o0.y, z)
			var c := Vector3(o1.x, o1.y, z)
			var d := Vector3(i1.x, i1.y, z)
			if side > 0:
				_tri(st, a, c, b2); _tri(st, a, d, c)
			else:
				_tri(st, a, b2, c); _tri(st, a, c, d)
		# Außenwand
		var p0 := Vector3(o0.x, o0.y, hz)
		var p1 := Vector3(o1.x, o1.y, hz)
		var p2 := Vector3(o1.x, o1.y, -hz)
		var p3 := Vector3(o0.x, o0.y, -hz)
		_tri(st, p0, p1, p2); _tri(st, p0, p2, p3)
		# Lochwand
		var q0 := Vector3(i0.x, i0.y, hz)
		var q1 := Vector3(i1.x, i1.y, hz)
		var q2 := Vector3(i1.x, i1.y, -hz)
		var q3 := Vector3(i0.x, i0.y, -hz)
		_tri(st, q0, q2, q1); _tri(st, q0, q3, q2)
	st.generate_normals()
	var mesh := st.commit()
	_meshes[key] = mesh
	return mesh


static func _tri(st: SurfaceTool, a: Vector3, b2: Vector3, c: Vector3) -> void:
	st.add_vertex(a)
	st.add_vertex(b2)
	st.add_vertex(c)


static func make_gear(parent: Node, r: float, c: Color, shiny_mat := true) -> Node3D:
	var g := Node3D.new()
	parent.add_child(g)
	var m: Material = shiny(c) if shiny_mat else mat(c)
	mi(gear_mesh(r, r * 0.8, 10, r * 0.32, r * 0.28), m, g)
	# Speichen + Nabe
	for k in 3:
		box(g, Vector3(r * 1.5, r * 0.16, r * 0.22), m, Vector3.ZERO, Vector3(0, 0, k * 60))
	cyl(g, r * 0.3, r * 0.3, r * 0.4, m, Vector3.ZERO, Vector3(90, 0, 0))
	return g


static func make_screw(parent: Node, c: Color) -> Node3D:
	var s := Node3D.new()
	parent.add_child(s)
	var m := shiny(c)
	cyl(s, 0.32, 0.32, 0.12, m, Vector3(0, 0.3, 0))
	cyl(s, 0.12, 0.06, 0.55, m, Vector3(0, 0.0, 0))
	for k in 4:
		cyl(s, 0.16, 0.16, 0.04, m, Vector3(0, 0.12 - k * 0.11, 0))
	box(s, Vector3(0.5, 0.05, 0.08), mat(c.darkened(0.55)), Vector3(0, 0.37, 0))
	box(s, Vector3(0.08, 0.05, 0.5), mat(c.darkened(0.55)), Vector3(0, 0.37, 0))
	return s


static func make_nut(parent: Node, c := Color(0.75, 0.78, 0.82)) -> Node3D:
	var s := Node3D.new()
	parent.add_child(s)
	mi(cyl_mesh(0.22, 0.22, 0.14, 6), shiny(c), s, Vector3.ZERO, Vector3(90, 0, 0))
	mi(cyl_mesh(0.09, 0.09, 0.16, 8), mat(BLACK), s, Vector3.ZERO, Vector3(90, 0, 0))
	return s

# ------------------------------------------------------------------ Kleinkram

static func label3d(parent: Node, text: String, pos: Vector3, size := 64, col := Color.WHITE) -> Label3D:
	var l := Label3D.new()
	l.text = text
	l.position = pos
	l.font_size = size
	l.outline_size = 14
	l.modulate = col
	l.outline_modulate = Color(0.1, 0.06, 0.02)
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.font = load("res://assets/fonts/LilitaOne-Regular.ttf")
	l.pixel_size = 0.01
	parent.add_child(l)
	return l


static func poof(parent: Node, pos: Vector3, c := Color(1, 1, 1, 0.9), amount := 18, size := 0.4) -> void:
	var p := CPUParticles3D.new()
	p.one_shot = true
	p.emitting = true
	p.amount = amount
	p.lifetime = 0.6
	p.explosiveness = 0.95
	p.direction = Vector3.UP
	p.spread = 180
	p.initial_velocity_min = 2.5
	p.initial_velocity_max = 5.5
	p.gravity = Vector3(0, -3, 0)
	p.scale_amount_min = size * 0.6
	p.scale_amount_max = size * 1.3
	var sc := Curve.new()
	sc.add_point(Vector2(0, 1))
	sc.add_point(Vector2(1, 0))
	p.scale_amount_curve = sc
	p.mesh = sphere_mesh(0.5, 8)
	var m := mat(c, 1.0, 0.0, true)
	p.material_override = m
	p.position = pos
	parent.add_child(p)
	p.finished.connect(p.queue_free)


static func sparkles(parent: Node3D, c := Color(1, 0.95, 0.5), radius := 1.0) -> CPUParticles3D:
	var p := CPUParticles3D.new()
	p.amount = 10
	p.lifetime = 1.2
	p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
	p.emission_sphere_radius = radius
	p.direction = Vector3.UP
	p.spread = 30
	p.initial_velocity_min = 0.3
	p.initial_velocity_max = 0.8
	p.gravity = Vector3.ZERO
	p.scale_amount_min = 0.06
	p.scale_amount_max = 0.14
	var sc := Curve.new()
	sc.add_point(Vector2(0, 0))
	sc.add_point(Vector2(0.3, 1))
	sc.add_point(Vector2(1, 0))
	p.scale_amount_curve = sc
	var qm := QuadMesh.new()
	qm.size = Vector2(1, 1)
	p.mesh = qm
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = c
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.albedo_texture = star_tex()
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	p.material_override = m
	parent.add_child(p)
	return p


static func star_tex() -> Texture2D:
	if _texs.has("star"):
		return _texs["star"]
	var s := 32
	var img := Image.create(s, s, false, Image.FORMAT_RGBA8)
	for y in s:
		for x in s:
			var d := Vector2(x - 15.5, y - 15.5)
			var a := maxf(0.0, 1.0 - (absf(d.x) * absf(d.y)) / 18.0 - d.length() / 17.0)
			img.set_pixel(x, y, Color(1, 1, 1, clampf(a * 1.6, 0, 1)))
	var t := ImageTexture.create_from_image(img)
	_texs["star"] = t
	return t


static func blob_tex() -> Texture2D:
	if _texs.has("blob"):
		return _texs["blob"]
	var s := 64
	var img := Image.create(s, s, false, Image.FORMAT_RGBA8)
	for y in s:
		for x in s:
			var d := Vector2(x - 31.5, y - 31.5).length() / 31.5
			img.set_pixel(x, y, Color(0, 0, 0, clampf((1.0 - d) * 1.8, 0, 0.55)))
	var t := ImageTexture.create_from_image(img)
	_texs["blob"] = t
	return t
