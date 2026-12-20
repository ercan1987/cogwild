extends Node3D
## Grundlage aller Welten: Umgebung, Gelände aus Höhenfunktion, Wasser, Deko, Platzierhilfen,
## Bonus-Fass-Minispiel. Konkrete Welten erben davon und überschreiben build() und h().

const TERRAIN_SHADER := """
shader_type spatial;
render_mode diffuse_lambert, specular_disabled;
uniform sampler2D tex_top : source_color, filter_linear_mipmap, repeat_enable;
uniform sampler2D tex_side : source_color, filter_linear_mipmap, repeat_enable;
uniform float scale = 0.18;
varying vec3 wpos;
varying vec3 wnorm;
void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
void fragment() {
	vec3 n = pow(abs(wnorm), vec3(4.0));
	n /= (n.x + n.y + n.z);
	vec3 top = texture(tex_top, wpos.xz * scale).rgb;
	vec3 sx = texture(tex_side, wpos.zy * scale * vec2(1.0, 1.6)).rgb;
	vec3 sz = texture(tex_side, wpos.xy * scale * vec2(1.0, 1.6)).rgb;
	vec3 t = top * n.y + sx * n.x + sz * n.z;
	ALBEDO = pow(COLOR.rgb, vec3(2.2)) * t;
	ROUGHNESS = 1.0;
}
"""

const WATER_SHADER := """
shader_type spatial;
render_mode blend_mix, cull_disabled, depth_draw_opaque, specular_schlick_ggx;
uniform vec4 shallow : source_color = vec4(0.35, 0.8, 0.95, 1.0);
uniform vec4 deep : source_color = vec4(0.1, 0.4, 0.8, 1.0);
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
uniform vec4 hole = vec4(1e6, 1e6, 1e6, 1e6);
varying vec3 wpos;
void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	VERTEX.y += sin(wpos.x * 0.35 + TIME * 1.6) * 0.08 + cos(wpos.z * 0.3 + TIME * 1.2) * 0.08;
}
void fragment() {
	if (wpos.x > hole.x && wpos.x < hole.z && wpos.z > hole.y && wpos.z < hole.w) { discard; }
	vec2 uv = wpos.xz * 0.06;
	float a = texture(noise_tex, uv + vec2(TIME * 0.02, TIME * 0.013)).r;
	float b = texture(noise_tex, uv * 1.7 - vec2(TIME * 0.017, -TIME * 0.021)).r;
	float c = a * b;
	vec3 col = mix(deep.rgb, shallow.rgb, smoothstep(0.35, 0.8, c * 1.4));
	col += vec3(1.0) * smoothstep(0.78, 0.85, c * 1.2) * 0.5;
	ALBEDO = col;
	ALPHA = 0.78;
	ROUGHNESS = 0.08;
	SPECULAR = 0.7;
}
"""

var world_id := "hub"
var kill_y := -30.0
var waters: Array = []  # [{rect: Rect2, y: float}]
var spawns := {}
var music := "music_hub"
var music_var := ""
var robot_gear_pos := Vector3.ZERO
var _screw_n := {}
var _robot_n := 0
var player: Node3D
var bonus := {}
var env: WorldEnvironment
var sun: DirectionalLight3D
var _gm_list: Array = []
var title_mode := false
var bounds_r := 110.0
var _fog_col := Color.WHITE


func _ready() -> void:
	add_to_group("world")


# ================================================================== zu überschreiben

func build() -> void:
	pass


func h(_x: float, _z: float) -> float:
	return 0.0


func on_enter() -> void:
	pass


# ================================================================== Umgebung

func setup_env(top: Color, horizon: Color, fog: Color, fog_density := 0.0035, sun_dir := Vector3(-0.5, -1.0, -0.35), sun_col := Color(1.0, 0.96, 0.86)) -> void:
	env = WorldEnvironment.new()
	var e := Environment.new()
	e.background_mode = Environment.BG_SKY
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = top
	sm.sky_horizon_color = horizon
	sm.ground_bottom_color = horizon.darkened(0.2)
	sm.ground_horizon_color = horizon
	sm.sun_angle_max = 20.0
	sm.sky_curve = 0.12
	sky.sky_material = sm
	e.sky = sky
	e.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	e.ambient_light_energy = 0.75
	e.ambient_light_sky_contribution = 0.6
	e.ambient_light_color = Color(0.95, 0.95, 1.0)
	e.fog_enabled = true
	e.fog_mode = Environment.FOG_MODE_DEPTH
	e.fog_light_color = fog
	e.fog_density = 0.75
	e.fog_depth_begin = 70.0
	e.fog_depth_end = 360.0
	e.fog_depth_curve = 1.4
	e.fog_sky_affect = 0.0
	e.tonemap_mode = Environment.TONE_MAPPER_LINEAR
	e.tonemap_exposure = 1.0
	_fog_col = fog
	e.glow_enabled = true
	e.glow_intensity = 0.35
	e.glow_bloom = 0.05
	e.glow_hdr_threshold = 1.2
	env.environment = e
	add_child(env)
	sun = DirectionalLight3D.new()
	sun.light_color = sun_col
	sun.light_energy = 1.15
	sun.shadow_enabled = false
	add_child(sun)
	sun.look_at_from_position(Vector3.ZERO, sun_dir.normalized(), Vector3.UP if absf(sun_dir.normalized().y) < 0.99 else Vector3.FORWARD)


func clouds(count: int, radius: float, height: float) -> void:
	var m := B.mat(Color(1, 1, 1), 1.0, 0.0, true)
	var rng := RandomNumberGenerator.new()
	rng.seed = world_id.hash()
	for i in count:
		var a := TAU * i / count + rng.randf() * 0.3
		var c := Node3D.new()
		c.position = Vector3(cos(a) * radius, height + rng.randf_range(-15, 25), sin(a) * radius)
		add_child(c)
		for k in 5:
			var s := rng.randf_range(6, 12)
			B.mi(B.sphere_mesh(1.0, 10), m, c, Vector3(rng.randf_range(-12, 12), rng.randf_range(-2, 3), rng.randf_range(-6, 6)), Vector3.ZERO, Vector3(s * 1.3, s * 0.7, s))


# ================================================================== Gelände

func make_terrain(size: float, cells: int, color_fn: Callable, tex_top := "grass", tex_side := "rock") -> StaticBody3D:
	var n := cells + 1
	var step := size / cells
	var half := size * 0.5
	var verts := PackedVector3Array()
	var norms := PackedVector3Array()
	var cols := PackedColorArray()
	var idx := PackedInt32Array()
	verts.resize(n * n)
	norms.resize(n * n)
	cols.resize(n * n)
	var hs := PackedFloat32Array()
	hs.resize(n * n)
	for j in n:
		for i in n:
			var x := -half + i * step
			var z := -half + j * step
			hs[j * n + i] = h(x, z)
	for j in n:
		for i in n:
			var x := -half + i * step
			var z := -half + j * step
			var y := hs[j * n + i]
			var hl := hs[j * n + maxi(i - 1, 0)]
			var hr := hs[j * n + mini(i + 1, cells)]
			var hd := hs[maxi(j - 1, 0) * n + i]
			var hu := hs[mini(j + 1, cells) * n + i]
			var nrm := Vector3(hl - hr, 2.0 * step, hd - hu).normalized()
			verts[j * n + i] = Vector3(x, y, z)
			norms[j * n + i] = nrm
			cols[j * n + i] = color_fn.call(x, z, y, nrm)
	for j in cells:
		for i in cells:
			var a := j * n + i
			var b2 := a + 1
			var c := a + n
			var d := c + 1
			if (i + j) % 2 == 0:
				idx.append_array([a, b2, d, a, d, c])
			else:
				idx.append_array([a, b2, c, b2, d, c])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_NORMAL] = norms
	arr[Mesh.ARRAY_COLOR] = cols
	arr[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var sm := ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = TERRAIN_SHADER
	sm.shader = sh
	sm.set_shader_parameter("tex_top", B.tex(tex_top))
	sm.set_shader_parameter("tex_side", B.tex(tex_side))
	var body := StaticBody3D.new()
	body.name = "Terrain"
	add_child(body)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	mi.material_override = sm
	body.add_child(mi)
	var faces := PackedVector3Array()
	faces.resize(idx.size())
	for k in idx.size():
		faces[k] = verts[idx[k]]
	var shape := ConcavePolygonShape3D.new()
	shape.set_faces(faces)
	var cs := CollisionShape3D.new()
	cs.shape = shape
	body.add_child(cs)
	return body


static func smooth(e0: float, e1: float, x: float) -> float:
	var t := clampf((x - e0) / (e1 - e0), 0.0, 1.0)
	return t * t * (3.0 - 2.0 * t)


static func bump(x: float, z: float, cx: float, cz: float, r: float, hgt: float) -> float:
	var d2 := ((x - cx) * (x - cx) + (z - cz) * (z - cz)) / (r * r)
	return hgt * exp(-d2 * 2.0)


static func plateau(x: float, z: float, cx: float, cz: float, r: float, hgt: float, edge := 3.0) -> float:
	var d := Vector2(x - cx, z - cz).length()
	return hgt * (1.0 - smooth(r - edge, r, d))


static func seg_dist(p: Vector2, a: Vector2, b2: Vector2) -> float:
	var ab := b2 - a
	var t := clampf((p - a).dot(ab) / ab.length_squared(), 0.0, 1.0)
	return p.distance_to(a + ab * t)


# ================================================================== Wasser

func add_water(rect: Rect2, y: float, hole := Rect2()) -> void:
	waters.append({"rect": rect, "y": y})
	var pm := PlaneMesh.new()
	pm.size = rect.size
	pm.subdivide_width = int(rect.size.x / 4.0)
	pm.subdivide_depth = int(rect.size.y / 4.0)
	var sm := ShaderMaterial.new()
	var sh := Shader.new()
	sh.code = WATER_SHADER
	sm.shader = sh
	var nt := NoiseTexture2D.new()
	nt.seamless = true
	nt.width = 256
	nt.height = 256
	var fn := FastNoiseLite.new()
	fn.frequency = 0.02
	nt.noise = fn
	sm.set_shader_parameter("noise_tex", nt)
	if hole.size != Vector2.ZERO:
		sm.set_shader_parameter("hole", Vector4(hole.position.x, hole.position.y, hole.end.x, hole.end.y))
	var mi := MeshInstance3D.new()
	mi.mesh = pm
	mi.material_override = sm
	mi.position = Vector3(rect.position.x + rect.size.x * 0.5, y, rect.position.y + rect.size.y * 0.5)
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(mi)


func set_underwater(on: bool) -> void:
	if not env:
		return
	var e := env.environment
	if on:
		e.fog_mode = Environment.FOG_MODE_EXPONENTIAL
		e.fog_light_color = Color(0.15, 0.45, 0.75)
		e.fog_density = 0.06
		e.fog_sky_affect = 1.0
	else:
		e.fog_mode = Environment.FOG_MODE_DEPTH
		e.fog_light_color = _fog_col
		e.fog_density = 0.75
		e.fog_sky_affect = 0.0


func water_y(pos: Vector3) -> float:
	for w in waters:
		if (w.rect as Rect2).has_point(Vector2(pos.x, pos.z)):
			return w.y
	return -1e6


func ground_y(pos: Vector3) -> float:
	var q := PhysicsRayQueryParameters3D.create(pos + Vector3(0, 2.0, 0), pos + Vector3(0, -30, 0), 1)
	var hit := get_world_3d().direct_space_state.intersect_ray(q)
	if hit:
		return hit.position.y
	return h(pos.x, pos.z)


func is_blocked(pos: Vector3) -> bool:
	var gy := h(pos.x, pos.z)
	return water_y(pos) > gy + 0.2


# ================================================================== Platzieren

func gy(x: float, z: float) -> float:
	return h(x, z)


func at(x: float, z: float, yoff := 0.0) -> Vector3:
	return Vector3(x, h(x, z) + yoff, z)


func spawn_pickup(kind: String, id: String, pos: Vector3, extra := {}) -> Node3D:
	var p := preload("res://scripts/pickup.gd").new()
	p.setup(kind, id, pos, extra)
	add_child(p)
	return p


func screw(ch: String, pos: Vector3) -> void:
	var n: int = _screw_n.get(ch, 0)
	_screw_n[ch] = n + 1
	spawn_pickup("screw", "%s:%s:s%d" % [world_id, ch, n], pos, {"char": ch})


func screw_line(ch: String, a: Vector3, b2: Vector3, count: int, ground := true, yoff := 1.0) -> void:
	for i in count:
		var t := float(i) / maxf(1.0, count - 1)
		var p := a.lerp(b2, t)
		if ground:
			p.y = h(p.x, p.z) + yoff
		screw(ch, p)


func screw_ring(ch: String, c: Vector3, r: float, count: int, ground := true, yoff := 1.0) -> void:
	for i in count:
		var a := TAU * i / count
		var p := c + Vector3(cos(a) * r, 0, sin(a) * r)
		if ground:
			p.y = h(p.x, p.z) + yoff
		screw(ch, p)


func screw_arc(ch: String, a: Vector3, b2: Vector3, count: int, height: float) -> void:
	for i in count:
		var t := float(i) / maxf(1.0, count - 1)
		var p := a.lerp(b2, t)
		p.y += sin(t * PI) * height
		screw(ch, p)


func gear(name_id: String, pos: Vector3) -> Node3D:
	return spawn_pickup("gear", "%s:g_%s" % [world_id, name_id], pos)


func robot(pos: Vector3, c: Color) -> void:
	spawn_pickup("robot", "%s:r%d" % [world_id, _robot_n], pos, {"color": c})
	_robot_n += 1


func enemy(kind: String, pos: Vector3, tg := "") -> Node3D:
	var e := preload("res://scripts/enemy.gd").new()
	e.setup(kind, pos, self, tg)
	add_child(e)
	return e


func npc(who: String, pos: Vector3, fn: Callable, yaw := 0.0) -> Node3D:
	var n := preload("res://scripts/npc.gd").new()
	n.setup(who, pos, fn, yaw)
	add_child(n)
	return n


func prop(kind: String, pos: Vector3, tg := "", opts := {}) -> Node3D:
	var p := preload("res://scripts/props.gd").new()
	p.setup(kind, pos, self, tg, opts)
	add_child(p)
	return p


func gear_reveal(name_id: String, pos: Vector3, msg := "") -> void:
	var id := "%s:g_%s" % [world_id, name_id]
	if Game.has(id):
		return
	B.poof(self, pos, Color(1, 0.9, 0.4, 0.9), 30, 0.6)
	Audio.sfx("tag")
	gear(name_id, pos)
	if msg != "" and Game.main:
		Game.main.hud_toast(msg, 2.2)


# ================================================================== Deko im Rare-Stil

func plat(pos: Vector3, size: Vector3, c := Color(0.75, 0.6, 0.4), tex := "wood") -> StaticBody3D:
	return B.static_box(self, pos, size, B.tmat(tex, c, 0.5))


func cplat(pos: Vector3, r: float, hgt: float, c := Color(0.8, 0.6, 0.35), tex := "wood", top_c = null) -> StaticBody3D:
	var b2 := B.static_cyl(self, pos, r, hgt, B.tmat(tex, c, 0.5), 18)
	if top_c != null:
		B.cyl(b2, r + 0.02, r + 0.02, 0.12, B.tmat("grass", top_c, 0.4), Vector3(0, hgt * 0.5, 0), Vector3.ZERO, 18)
	return b2


func tree(x: float, z: float, s := 1.0, kind := 0) -> void:
	var p := at(x, z, -0.2)
	var t := Node3D.new()
	t.position = p
	add_child(t)
	var trunk_c := Color(0.55, 0.36, 0.2)
	var body := StaticBody3D.new()
	t.add_child(body)
	B.cyl(body, 0.35 * s, 0.6 * s, 4.5 * s, B.tmat("wood", trunk_c, 0.6), Vector3(0, 2.25 * s, 0), Vector3.ZERO, 10)
	var cs := CollisionShape3D.new()
	var sh := CylinderShape3D.new()
	sh.radius = 0.55 * s
	sh.height = 4.5 * s
	cs.shape = sh
	cs.position.y = 2.25 * s
	body.add_child(cs)
	var leaf: Color = [Color(0.3, 0.72, 0.25), Color(0.45, 0.8, 0.25), Color(0.25, 0.6, 0.3)][kind % 3]
	if kind == 3:
		# Tannenbaum
		for k in 3:
			B.cone(t, (2.4 - k * 0.6) * s, 2.4 * s, B.tmat("leaf", Color(0.2, 0.55, 0.3), 0.5), Vector3(0, (3.4 + k * 1.4) * s, 0), Vector3.ZERO, 9)
		return
	B.mi(B.sphere_mesh(1.0, 12), B.tmat("leaf", leaf, 0.5), t, Vector3(0, 5.2 * s, 0), Vector3.ZERO, Vector3(2.4, 2.0, 2.4) * s)
	B.mi(B.sphere_mesh(1.0, 10), B.tmat("leaf", leaf.lightened(0.1), 0.5), t, Vector3(1.3 * s, 4.6 * s, 0.4 * s), Vector3.ZERO, Vector3(1.4, 1.2, 1.4) * s)
	B.mi(B.sphere_mesh(1.0, 10), B.tmat("leaf", leaf.darkened(0.08), 0.5), t, Vector3(-1.1 * s, 4.8 * s, -0.6 * s), Vector3.ZERO, Vector3(1.5, 1.3, 1.5) * s)
	if kind == 1:
		for k in 4:
			B.sphere(t, 0.22 * s, B.RED, Vector3(cos(k * 1.7) * 1.9 * s, 4.8 * s + sin(k * 2.3) * 0.6 * s, sin(k * 1.7) * 1.9 * s))


func palm(x: float, z: float, s := 1.0) -> void:
	var t := Node3D.new()
	t.position = at(x, z, -0.2)
	add_child(t)
	var p := Vector3.ZERO
	var lean := Vector3(randf_range(-0.25, 0.25), 1, randf_range(-0.25, 0.25)).normalized()
	for k in 6:
		B.cyl(t, 0.32 * s, 0.38 * s, 1.1 * s, B.tmat("wood", Color(0.7, 0.55, 0.35), 0.6), p + lean * 0.55 * s, Vector3(lean.z * 40, 0, -lean.x * 40), 8)
		p += lean * 1.05 * s
		lean = (lean + Vector3(lean.x, 0, lean.z) * 0.15).normalized()
	for k in 7:
		var a := TAU * k / 7.0
		var leaf := B.box(t, Vector3(0.6 * s, 0.08, 3.2 * s), B.mat(Color(0.3, 0.75, 0.3)), p + Vector3(cos(a), -0.2, sin(a)) * 1.4 * s)
		leaf.rotation = Vector3(0.45, -a + PI * 0.5, 0)
	for k in 3:
		B.sphere(t, 0.28 * s, Color(0.5, 0.35, 0.15), p + Vector3(cos(k * 2.1) * 0.4, -0.3, sin(k * 2.1) * 0.4) * s)
	var body := StaticBody3D.new()
	t.add_child(body)
	var cs := CollisionShape3D.new()
	var sh := CylinderShape3D.new()
	sh.radius = 0.4 * s
	sh.height = 3.0 * s
	cs.shape = sh
	cs.position.y = 1.5 * s
	body.add_child(cs)


func mushroom(x: float, z: float, s := 1.0, c := Color(0.95, 0.25, 0.2), solid := true) -> void:
	var t := Node3D.new()
	t.position = at(x, z, -0.1)
	add_child(t)
	B.cyl(t, 0.35 * s, 0.45 * s, 1.4 * s, B.mat(Color(1, 0.95, 0.85)), Vector3(0, 0.7 * s, 0))
	var cap := B.sphere(t, 1.1 * s, c, Vector3(0, 1.5 * s, 0), Vector3(1, 0.55, 1))
	for k in 6:
		var a := TAU * k / 6.0
		B.sphere(cap, 0.18, B.WHITE, Vector3(cos(a) * 0.65, 0.55, sin(a) * 0.65), Vector3(1, 0.5, 1))
	if solid:
		var body := StaticBody3D.new()
		t.add_child(body)
		var cs := CollisionShape3D.new()
		var sh := CylinderShape3D.new()
		sh.radius = 1.05 * s
		sh.height = 0.6 * s
		cs.shape = sh
		cs.position.y = 1.65 * s
		body.add_child(cs)
		var cs2 := CollisionShape3D.new()
		var sh2 := CylinderShape3D.new()
		sh2.radius = 0.4 * s
		sh2.height = 1.4 * s
		cs2.shape = sh2
		cs2.position.y = 0.7 * s
		body.add_child(cs2)


func rock(x: float, z: float, s := 1.0, c := Color(0.62, 0.56, 0.52)) -> void:
	var pos := at(x, z, 0.2 * s)
	var b2 := StaticBody3D.new()
	b2.position = pos
	b2.rotation.y = randf() * TAU
	add_child(b2)
	B.mi(B.sphere_mesh(1.0, 7), B.tmat("rock", c, 0.4), b2, Vector3.ZERO, Vector3(randf() * 20, 0, randf() * 20), Vector3(1.3, 0.8, 1.0) * s)
	var cs := CollisionShape3D.new()
	var sh := SphereShape3D.new()
	sh.radius = 0.85 * s
	cs.shape = sh
	b2.add_child(cs)


func fence(a: Vector3, b2: Vector3, posts := 6) -> void:
	var wood := B.tmat("wood", Color(0.8, 0.6, 0.38), 0.7)
	for i in posts:
		var t := float(i) / (posts - 1)
		var p := a.lerp(b2, t)
		p.y = h(p.x, p.z)
		B.cyl(self, 0.12, 0.14, 1.3, wood, p + Vector3(0, 0.6, 0), Vector3.ZERO, 6)
		B.sphere(self, 0.15, Color(0.75, 0.55, 0.35), p + Vector3(0, 1.3, 0))
		if i < posts - 1:
			var q := a.lerp(b2, float(i + 1) / (posts - 1))
			q.y = h(q.x, q.z)
			for yy in [0.5, 1.0]:
				var mid := (p + q) * 0.5 + Vector3(0, yy, 0)
				var rail := B.box(self, Vector3(0.1, 0.12, p.distance_to(q)), wood, mid)
				rail.look_at(q + Vector3(0, yy, 0), Vector3.UP)


func sign_post(x: float, z: float, text: String, yaw := 0.0) -> void:
	var p := at(x, z)
	var s := Node3D.new()
	s.position = p
	s.rotation_degrees.y = yaw
	add_child(s)
	B.cyl(s, 0.1, 0.12, 2.2, B.mat(B.WOOD), Vector3(0, 1.1, 0), Vector3.ZERO, 6)
	B.box(s, Vector3(2.4, 0.9, 0.12), B.tmat("wood", Color(0.85, 0.65, 0.4), 0.8), Vector3(0, 2.0, 0))
	var l := B.label3d(s, text, Vector3(0, 2.0, -0.08), 40, Color(0.25, 0.12, 0.05))
	l.billboard = BaseMaterial3D.BILLBOARD_DISABLED
	l.outline_size = 0
	l.rotation_degrees.y = 180
	l.width = 220
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART


func scatter_grass(count: int, area: Rect2, ok_fn: Callable) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = world_id.hash() + 3
	var tufts := MultiMesh.new()
	tufts.transform_format = MultiMesh.TRANSFORM_3D
	tufts.use_colors = true
	var cone := CylinderMesh.new()
	cone.top_radius = 0.0
	cone.bottom_radius = 0.16
	cone.height = 0.7
	cone.radial_segments = 4
	cone.rings = 1
	tufts.mesh = cone
	var flowers := MultiMesh.new()
	flowers.transform_format = MultiMesh.TRANSFORM_3D
	flowers.use_colors = true
	flowers.mesh = B.sphere_mesh(0.14, 6)
	var tl: Array[Transform3D] = []
	var tc: Array[Color] = []
	var fl: Array[Transform3D] = []
	var fc: Array[Color] = []
	var fcols := [Color(1, 0.95, 0.3), Color(1, 0.4, 0.5), Color(0.95, 0.95, 1.0), Color(0.6, 0.5, 1.0), Color(1, 0.6, 0.2)]
	for i in count:
		var x := rng.randf_range(area.position.x, area.end.x)
		var z := rng.randf_range(area.position.y, area.end.y)
		var y := h(x, z)
		if not ok_fn.call(x, z, y):
			continue
		if rng.randf() < 0.22:
			fl.append(Transform3D(Basis(), Vector3(x, y + 0.35, z)))
			fc.append(fcols[rng.randi() % fcols.size()])
		for k in 3:
			var off := Vector3(rng.randf_range(-0.25, 0.25), 0, rng.randf_range(-0.25, 0.25))
			var bas := Basis(Vector3(rng.randf_range(-0.3, 0.3), 0, rng.randf_range(-0.3, 0.3)).normalized() if k > 0 else Vector3.UP, rng.randf_range(0.1, 0.4) * (1 if k > 0 else 0))
			tl.append(Transform3D(bas.scaled(Vector3.ONE * rng.randf_range(0.7, 1.2)), Vector3(x, y + 0.3, z) + off))
			tc.append(Color(0.3, 0.7, 0.22).lerp(Color(0.5, 0.85, 0.3), rng.randf()))
	tufts.instance_count = tl.size()
	for i in tl.size():
		tufts.set_instance_transform(i, tl[i])
		tufts.set_instance_color(i, tc[i])
	flowers.instance_count = fl.size()
	for i in fl.size():
		flowers.set_instance_transform(i, fl[i])
		flowers.set_instance_color(i, fc[i])
	var m := StandardMaterial3D.new()
	m.vertex_color_use_as_albedo = true
	m.roughness = 1.0
	var a := MultiMeshInstance3D.new()
	a.multimesh = tufts
	a.material_override = m
	a.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(a)
	var fm := StandardMaterial3D.new()
	fm.vertex_color_use_as_albedo = true
	fm.emission_enabled = true
	fm.emission = Color(0.15, 0.15, 0.1)
	var b3 := MultiMeshInstance3D.new()
	b3.multimesh = flowers
	b3.material_override = fm
	add_child(b3)


func smoke(pos: Vector3) -> void:
	var p := CPUParticles3D.new()
	p.amount = 10
	p.lifetime = 3.0
	p.direction = Vector3.UP
	p.spread = 10
	p.initial_velocity_min = 1.0
	p.initial_velocity_max = 1.6
	p.gravity = Vector3(0.3, 0.2, 0)
	p.scale_amount_min = 0.6
	p.scale_amount_max = 1.2
	var sc := Curve.new()
	sc.add_point(Vector2(0, 0.4))
	sc.add_point(Vector2(1, 1.6))
	p.scale_amount_curve = sc
	p.mesh = B.sphere_mesh(0.5, 8)
	p.material_override = B.mat(Color(0.92, 0.92, 0.95, 0.7), 1.0, 0.0, true)
	p.position = pos
	add_child(p)


# ================================================================== Roboter -> Zahnrad

func on_robot() -> void:
	var need: int = Game.WORLDS[world_id].robots
	if need > 0 and Game.count("robot", world_id) >= need:
		gear_reveal("robots", robot_gear_pos, "Alle Aufzieh-Roboter gerettet!")
	elif Game.main:
		Game.main.hud_toast("Roboter %d/%d" % [Game.count("robot", world_id), need], 1.5)


# ================================================================== Bonus-Fass-Minispiel

func start_bonus(barrel: Node3D) -> void:
	var id := "%s:g_%s" % [world_id, barrel.tag]
	if Game.has(id):
		Game.main.hud_toast("Dieses Bonus-Fass hast du schon geschafft!", 1.6)
		return
	if not bonus.is_empty():
		return
	var arena := Node3D.new()
	arena.name = "BonusArena"
	arena.position = Vector3(0, 260, 0)
	add_child(arena)
	B.static_cyl(arena, Vector3(0, -0.5, 0), 15.0, 1.0, B.tmat("wood", Color(0.85, 0.65, 0.4), 0.4), 28)
	B.cyl(arena, 15.2, 13.5, 6.0, B.tmat("rock", Color(0.7, 0.6, 0.55), 0.3), Vector3(0, -4.0, 0), Vector3.ZERO, 28)
	for k in 16:
		var a := TAU * k / 16.0
		B.cyl(arena, 0.3, 0.3, 1.4, B.shiny(B.GOLD), Vector3(cos(a) * 14.6, 0.7, sin(a) * 14.6))
	# Hindernisse & Plattformen
	for k in 5:
		var a2 := TAU * k / 5.0 + 0.3
		B.static_box(arena, Vector3(cos(a2) * 7.5, 1.0, sin(a2) * 7.5), Vector3(2.4, 2.0, 2.4), B.tmat("wood", Color(0.95, 0.7, 0.35), 0.6))
	var rng := RandomNumberGenerator.new()
	rng.randomize()
	var cogs := 0
	for k in 12:
		var a3 := TAU * k / 12.0 + rng.randf() * 0.4
		var r := rng.randf_range(3.0, 12.5)
		var y := 1.2 if k % 3 != 0 else 3.4
		var p := preload("res://scripts/pickup.gd").new()
		p.setup("bonuscog", "", arena.position + Vector3(cos(a3) * r, y, sin(a3) * r))
		add_child(p)
		cogs += 1
	bonus = {"arena": arena, "left": cogs, "time": 30.0, "barrel": barrel, "id": barrel.tag, "won": false}
	Audio.sfx("barrel")
	Audio.sfx("warp")
	Game.main.fade(func():
		player.teleport(arena.position + Vector3(0, 0.5, 13.0), 0.0)
		Audio.music("music_minigame")
		Game.main.hud_toast("Sammle alle Bonus-Rädchen in 30 Sekunden!", 2.5))


func bonus_cog() -> void:
	if bonus.is_empty():
		return
	bonus.left -= 1
	Audio.sfx("screw", 1.0 + (12 - bonus.left) * 0.06)
	if bonus.left <= 0 and not bonus.won:
		bonus.won = true
		Audio.jingle("jingle_win")
		gear(bonus.id, bonus.arena.position + Vector3(0, 1.2, 0))
		B.poof(self, bonus.arena.position + Vector3(0, 1.5, 0), Color(1, 0.9, 0.4), 30, 0.6)


func _process_bonus(delta: float) -> void:
	if bonus.is_empty():
		return
	if not bonus.won:
		bonus.time -= delta
		if Game.main:
			Game.main.hud_timer(bonus.time)
		if bonus.time <= 0.0:
			Audio.jingle("jingle_gameover")
			Game.main.hud_toast("Zeit abgelaufen!", 2.0)
			end_bonus()
	else:
		if Game.main:
			Game.main.hud_timer(-1)


func gear_collected(id: String) -> void:
	Game.save_game()
	on_gear(id)


func on_gear(id: String) -> void:
	if not bonus.is_empty() and id.ends_with(":g_" + bonus.id):
		end_bonus()


func end_bonus() -> void:
	if bonus.is_empty():
		return
	var b2: Node3D = bonus.barrel
	var arena: Node3D = bonus.arena
	bonus = {}
	for n in get_children():
		if n.get("kind") == "bonuscog":
			n.queue_free()
	Game.main.hud_timer(-1)
	Game.main.fade(func():
		arena.queue_free()
		player.teleport(b2.global_position + b2.global_basis.z * 2.5 + Vector3(0, 0.3, 0))
		Audio.music(music, music_var))


func _process(delta: float) -> void:
	_process_bonus(delta)
